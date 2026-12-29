from datetime import date, timedelta
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from channel.models import Channel, ChannelUser
from daily_stats import types as daily_stats_types
from daily_stats.jobs import create_daily_statistics, update_users_cached_solved_stats
from daily_stats.models import DailyStat
from daily_stats.services import update_cached_solved_stats
from user.models import User

CHAT = "-100123"
OTHER_CHAT = "-100456"
TODAY = date(2026, 10, 4)


class FakeLeetcodeData:
    solved = 100

    def __init__(self, username):
        solved = type("Solved", (), {"cumulative": 50.0})
        self.computed = type("Computed", (), {"problemsSolved": solved})()

    def toJSON(self):
        return {"profile": {"userAvatar": ""}}


class DailyStatsTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.client.force_authenticate(get_user_model().objects.create(username="bot"))
        self.patcher = patch(
            "leetcode.services.LeetcodeService.get_data_from_username",
            side_effect=lambda username: FakeLeetcodeData(username),
        )
        self.patcher.start()
        self.addCleanup(self.patcher.stop)

    def create_user(self, username, solved=0, chat_ids=(CHAT,)):
        user = User.objects.create(username=username)
        user.solved = solved
        user.save()
        for chat_id in chat_ids:
            channel, _ = Channel.objects.get_or_create(chat_id=chat_id)
            ChannelUser.objects.get_or_create(user=user, channel=channel)
        return user

    def create_stat(self, user, days_ago, solved, placements=None):
        return DailyStat.objects.create(
            user=user,
            date=TODAY - timedelta(days=days_ago),
            solved=solved,
            solved_cml=solved / 2,
            placements=placements if placements is not None else {CHAT: 1},
        )


class CreateDailyStatisticsTest(DailyStatsTestCase):
    def test_creates_a_row_per_user_with_placements_of_every_channel(self):
        self.create_user("user1", solved=300)
        self.create_user("user2", solved=200)
        self.create_user("user3", solved=100, chat_ids=(CHAT, OTHER_CHAT))
        self.create_user("loner", chat_ids=())

        with patch("django.utils.timezone.localdate", return_value=TODAY):
            create_daily_statistics()

        stats = {
            stat.user.username: stat
            for stat in DailyStat.objects.filter(date=TODAY).select_related("user")
        }
        self.assertEqual(sorted(stats), ["user1", "user2", "user3"])
        self.assertEqual(stats["user1"].solved, 300)
        self.assertEqual(stats["user1"].solved_cml, 50.0)
        self.assertEqual(stats["user1"].placements, {CHAT: 1})
        self.assertEqual(stats["user2"].placements, {CHAT: 2})
        self.assertEqual(stats["user3"].placements, {CHAT: 3, OTHER_CHAT: 1})

    def test_is_idempotent_within_the_same_day(self):
        user = self.create_user("user1", solved=300)

        with patch("django.utils.timezone.localdate", return_value=TODAY):
            create_daily_statistics()
            user.solved = 350
            user.save()
            create_daily_statistics()

        self.assertEqual(DailyStat.objects.count(), 1)
        self.assertEqual(DailyStat.objects.get().solved, 350)

    def test_deletes_statistics_older_than_retention(self):
        user = self.create_user("user1", solved=300)
        kept = self.create_stat(user, daily_stats_types.RETENTION__DAYS, 1)
        pruned = self.create_stat(user, daily_stats_types.RETENTION__DAYS + 1, 1)

        with patch("django.utils.timezone.localdate", return_value=TODAY):
            create_daily_statistics()

        self.assertTrue(DailyStat.objects.filter(pk=kept.pk).exists())
        self.assertFalse(DailyStat.objects.filter(pk=pruned.pk).exists())

    def test_statistics_are_removed_with_the_user(self):
        user = self.create_user("user1", solved=300)

        with patch("django.utils.timezone.localdate", return_value=TODAY):
            create_daily_statistics()

        user.delete()
        self.assertEqual(DailyStat.objects.count(), 0)


class StatisticsEndpointTest(DailyStatsTestCase):
    def setUp(self):
        super().setUp()
        self.user1 = self.create_user("user1", solved=300)
        self.user2 = self.create_user("user2", solved=60)

        for days_ago, solved in [(89, 100), (20, 200), (3, 250), (0, 300)]:
            self.create_stat(self.user1, days_ago, solved)
        for days_ago, solved in [(89, 50), (0, 60)]:
            self.create_stat(self.user2, days_ago, solved, placements={CHAT: 2})

    def statistics(self, period=None):
        query = f"?period={period}" if period else ""
        with patch("django.utils.timezone.localdate", return_value=TODAY):
            return self.client.get(f"/api/v1/channels/{CHAT}/users/statistics/{query}")

    def test_returns_a_series_per_channel_user(self):
        response = self.statistics(period="month")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["period"], "month")
        self.assertEqual(response.data["from_date"], str(TODAY - timedelta(days=29)))
        self.assertEqual(response.data["to_date"], str(TODAY))

        users = response.data["users"]
        self.assertEqual([user["username"] for user in users], ["user1", "user2"])

        self.assertEqual(users[0]["solved"], 300)
        self.assertEqual(users[0]["placement"], 1)
        self.assertEqual(users[0]["solved_in_period"], 100)
        self.assertEqual(
            [
                (
                    point["date"],
                    point["solved"],
                    point["solved_cml"],
                    point["placement"],
                )
                for point in users[0]["points"]
            ],
            [
                (str(TODAY - timedelta(days=20)), 200, 100.0, 1),
                (str(TODAY - timedelta(days=3)), 250, 125.0, 1),
                (str(TODAY), 300, 150.0, 1),
            ],
        )
        self.assertEqual(users[1]["placement"], 2)
        self.assertEqual(users[1]["solved_in_period"], 0)

    def test_period_limits_the_amount_of_returned_points(self):
        response = self.statistics(period="week")
        users = response.data["users"]

        self.assertEqual(response.data["from_date"], str(TODAY - timedelta(days=6)))
        self.assertEqual(
            [(point["date"], point["solved"]) for point in users[0]["points"]],
            [(str(TODAY - timedelta(days=3)), 250), (str(TODAY), 300)],
        )
        self.assertEqual(users[0]["solved_in_period"], 50)

    def test_three_months_period_returns_the_whole_retention(self):
        response = self.statistics(period="3_months")
        users = response.data["users"]

        self.assertEqual(response.data["from_date"], str(TODAY - timedelta(days=89)))
        self.assertEqual(len(users[0]["points"]), 4)
        self.assertEqual(len(users[1]["points"]), 2)
        self.assertEqual(users[0]["solved_in_period"], 200)

    def test_defaults_to_month_when_period_is_not_given(self):
        response = self.statistics()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["period"], "month")

    def test_rejects_unknown_period(self):
        response = self.statistics(period="year")

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.data["error"], "INVALID_PERIOD")

    def test_returns_channel_not_found_for_unknown_channel(self):
        with patch("django.utils.timezone.localdate", return_value=TODAY):
            response = self.client.get("/api/v1/channels/-100999/users/statistics/")

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.data["error"], "CHANNEL_NOT_FOUND")

    def test_users_without_statistics_are_still_returned(self):
        self.create_user("user3", solved=10)

        users = self.statistics(period="week").data["users"]

        self.assertEqual(
            [user["username"] for user in users], ["user1", "user2", "user3"]
        )
        self.assertEqual(users[2]["placement"], 3)
        self.assertEqual(users[2]["points"], [])
        self.assertEqual(users[2]["solved_in_period"], 0)


class CachedSolvedStatsTest(DailyStatsTestCase):
    def test_computes_and_caches_all_six_windows(self):
        user = self.create_user("user1", solved=500)
        for days_ago, solved in [
            (400, 10),  # outside 365-day window
            (365, 100),
            (90, 250),
            (30, 350),
            (14, 420),
            (7, 460),
            (1, 492),
            (0, 498),
        ]:
            self.create_stat(user, days_ago, solved)

        original_updated_at = user.updated_at

        with patch("django.utils.timezone.localdate", return_value=TODAY):
            updated = update_cached_solved_stats()

        self.assertEqual(updated, 1)
        user.refresh_from_db()
        self.assertEqual(user.solved_last_day, 8)
        self.assertEqual(user.solved_last_7_days, 40)
        self.assertEqual(user.solved_last_14_days, 80)
        self.assertEqual(user.solved_last_30_days, 150)
        self.assertEqual(user.solved_last_90_days, 250)
        self.assertEqual(user.solved_last_365_days, 400)
        self.assertEqual(user.updated_at, original_updated_at)

        response = self.client.get(f"/api/v1/channels/{CHAT}/users/user1/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["user"]["solved_last_day"], 8)
        self.assertEqual(response.data["user"]["solved_last_7_days"], 40)
        self.assertEqual(response.data["user"]["solved_last_14_days"], 80)
        self.assertEqual(response.data["user"]["solved_last_30_days"], 150)
        self.assertEqual(response.data["user"]["solved_last_90_days"], 250)
        self.assertEqual(response.data["user"]["solved_last_365_days"], 400)

    def test_uses_constant_queries_and_skips_unchanged_users(self):
        for idx in range(5):
            user = self.create_user(f"user{idx}", solved=200 + idx * 10)
            self.create_stat(user, 10, 150)
            self.create_stat(user, 1, 195)

        with patch("django.utils.timezone.localdate", return_value=TODAY):
            with self.assertNumQueries(2):
                updated = update_cached_solved_stats()
            self.assertEqual(updated, 5)

            # Second run with no changes performs 1 SELECT and 0 UPDATEs
            with self.assertNumQueries(1):
                updated_again = update_cached_solved_stats()
            self.assertEqual(updated_again, 0)

    def test_no_daily_stats_and_negative_delta_default_to_zero(self):
        new_user = self.create_user("newuser", solved=50)
        dipped_user = self.create_user("dipped", solved=95)
        self.create_stat(dipped_user, 5, 100)

        with patch("django.utils.timezone.localdate", return_value=TODAY):
            update_users_cached_solved_stats()

        new_user.refresh_from_db()
        dipped_user.refresh_from_db()
        self.assertEqual(new_user.solved_last_90_days, 0)
        self.assertEqual(new_user.solved_last_365_days, 0)
        self.assertEqual(dipped_user.solved_last_7_days, 0)
        self.assertEqual(dipped_user.solved_last_90_days, 0)

    def test_channel_refresh_updates_cached_solved_stats_for_channel_users(self):
        user_in_channel = self.create_user("user1", solved=100, chat_ids=(CHAT,))
        other_user = self.create_user("user2", solved=100, chat_ids=(OTHER_CHAT,))
        self.create_stat(user_in_channel, 20, 60)
        self.create_stat(other_user, 20, 60)

        class UpdatedFakeData(FakeLeetcodeData):
            solved = 125

        with (
            patch("django.utils.timezone.localdate", return_value=TODAY),
            patch(
                "leetcode.services.LeetcodeService.get_data_from_username",
                side_effect=lambda username: UpdatedFakeData(username),
            ),
        ):
            response = self.client.get(f"/api/v1/channels/{CHAT}/refresh/")

        self.assertEqual(response.status_code, 200)
        user_in_channel.refresh_from_db()
        other_user.refresh_from_db()
        self.assertEqual(user_in_channel.solved, 125)
        self.assertEqual(user_in_channel.solved_last_30_days, 65)
        self.assertEqual(user_in_channel.solved_last_90_days, 65)
        # Other channel's user was not part of this channel refresh
        self.assertEqual(other_user.solved_last_90_days, 0)

    def test_single_user_refresh_updates_cached_solved_stats(self):
        user = self.create_user("user1", solved=100)
        self.create_stat(user, 5, 80)

        class UpdatedFakeData(FakeLeetcodeData):
            solved = 115

        with (
            patch("django.utils.timezone.localdate", return_value=TODAY),
            patch(
                "leetcode.services.LeetcodeService.get_data_from_username",
                side_effect=lambda username: UpdatedFakeData(username),
            ),
        ):
            response = self.client.get("/api/v1/users/user1/refresh/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["user"]["solved_last_7_days"], 35)
        self.assertEqual(response.data["user"]["solved_last_90_days"], 35)

    def test_channel_simplified_endpoint_exposes_and_sorts_by_period_fields(self):
        user1 = self.create_user("alice", solved=500, chat_ids=(CHAT,))
        user2 = self.create_user("bob", solved=200, chat_ids=(CHAT,))
        other = self.create_user("carol", solved=900, chat_ids=(OTHER_CHAT,))

        self.create_stat(user1, 20, 480)  # +20 in last 30d
        self.create_stat(user2, 20, 120)  # +80 in last 30d
        self.create_stat(other, 20, 100)  # +800 in last 30d (different channel)

        with patch("django.utils.timezone.localdate", return_value=TODAY):
            update_cached_solved_stats()

        response = self.client.get(
            f"/api/v1/channels/{CHAT}/users/simplified/"
            "?ordering=-user__solved_last_30_days,-user__solved"
        )

        self.assertEqual(response.status_code, 200)
        results = response.data["results"]
        self.assertEqual([r["user"]["username"] for r in results], ["bob", "alice"])
        self.assertEqual(results[0]["user"]["solved_last_30_days"], 80)
        self.assertEqual(results[1]["user"]["solved_last_30_days"], 20)
        self.assertIn("solved_last_day", results[0]["user"])
        self.assertIn("solved_last_365_days", results[0]["user"])
