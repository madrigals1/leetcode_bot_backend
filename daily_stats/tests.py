from datetime import date, timedelta
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from channel.models import Channel, ChannelUser
from daily_stats.jobs import create_daily_statistics
from daily_stats.models import DailyStat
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
        kept = self.create_stat(user, 90, 1)
        pruned = self.create_stat(user, 91, 1)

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


class UserSolvedLast90DaysTest(DailyStatsTestCase):
    def get_channel_user(self, username):
        with patch("django.utils.timezone.localdate", return_value=TODAY):
            return self.client.get(f"/api/v1/channels/{CHAT}/users/{username}/")

    def test_returns_solved_delta_in_last_90_days(self):
        user = self.create_user("user1", solved=305)
        self.create_stat(user, 95, 10)  # outside 90-day window
        self.create_stat(user, 89, 100)  # earliest inside 90-day window
        self.create_stat(user, 0, 300)

        response = self.get_channel_user("user1")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["user"]["solved_last_90_days"], 205)

    def test_returns_zero_when_user_has_no_daily_stats(self):
        self.create_user("newuser", solved=50)

        response = self.get_channel_user("newuser")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["user"]["solved_last_90_days"], 0)

    def test_clamps_negative_delta_to_zero(self):
        user = self.create_user("user1", solved=95)
        self.create_stat(user, 5, 100)

        response = self.get_channel_user("user1")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["user"]["solved_last_90_days"], 0)

    def test_users_list_endpoint_includes_solved_last_90_days(self):
        user1 = self.create_user("user1", solved=150)
        self.create_stat(user1, 10, 110)
        self.create_user("user2", solved=40)

        with patch("django.utils.timezone.localdate", return_value=TODAY):
            response = self.client.get("/api/v1/users/")

        self.assertEqual(response.status_code, 200)
        by_username = {
            item["username"]: item["solved_last_90_days"]
            for item in response.data["results"]
        }
        self.assertEqual(by_username, {"user1": 40, "user2": 0})
