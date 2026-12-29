import json
from datetime import date, datetime, timedelta, timezone
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import SimpleTestCase, TestCase
from rest_framework.test import APIClient

from channel.models import Channel, ChannelUser
from leetcode.utils import calculate_streak_stats
from meta.throttling import AuthRateThrottle
from user.models import User


class AuthRateThrottleTests(SimpleTestCase):
    def setUp(self):
        cache.clear()
        self.client = APIClient()

    def tearDown(self):
        cache.clear()

    def test_auth_endpoints_are_throttled(self):
        endpoints = [
            "/api/v1/auth/login/",
            "/api/token/",
            "/api/token/refresh/",
            "/api/token/verify/",
        ]
        with patch.dict(AuthRateThrottle.THROTTLE_RATES, {"auth": "2/minute"}):
            for endpoint in endpoints:
                cache.clear()
                first = self.client.post(endpoint, {})
                second = self.client.post(endpoint, {})
                third = self.client.post(endpoint, {})
                self.assertNotEqual(first.status_code, 429, endpoint)
                self.assertNotEqual(second.status_code, 429, endpoint)
                self.assertEqual(third.status_code, 429, endpoint)

    def test_spoofed_xff_prefix_cannot_bypass_throttle(self):
        with patch.dict(AuthRateThrottle.THROTTLE_RATES, {"auth": "2/minute"}):
            self.client.post(
                "/api/v1/auth/login/",
                {},
                HTTP_X_FORWARDED_FOR="1.1.1.1, 203.0.113.5",
            )
            self.client.post(
                "/api/v1/auth/login/",
                {},
                HTTP_X_FORWARDED_FOR="2.2.2.2, 203.0.113.5",
            )
            third = self.client.post(
                "/api/v1/auth/login/",
                {},
                HTTP_X_FORWARDED_FOR="3.3.3.3, 203.0.113.5",
            )
            self.assertEqual(third.status_code, 429)


def _calendar_for_days(today: date, days_ago_list) -> str:
    payload = {}
    for d in days_ago_list:
        dt = datetime(
            today.year, today.month, today.day, tzinfo=timezone.utc
        ) - timedelta(days=d)
        payload[str(int(dt.timestamp()))] = 2
    return json.dumps(payload)


class CalculateStreakStatsTests(SimpleTestCase):
    TODAY = date(2026, 12, 29)

    def test_handles_empty_and_invalid_calendars(self):
        self.assertEqual(calculate_streak_stats("", self.TODAY), (0, 0, 0))
        self.assertEqual(calculate_streak_stats(None, self.TODAY), (0, 0, 0))
        self.assertEqual(calculate_streak_stats("not-json", self.TODAY), (0, 0, 0))
        self.assertEqual(calculate_streak_stats("[]", self.TODAY), (0, 0, 0))
        self.assertEqual(calculate_streak_stats("{}", self.TODAY), (0, 0, 0))

    def test_counts_active_streak_including_today(self):
        cal = _calendar_for_days(self.TODAY, [0, 1, 2, 3, 10, 11, 12, 13, 14, 15, 40])
        current, longest, active_30 = calculate_streak_stats(cal, self.TODAY)
        self.assertEqual(current, 4)
        self.assertEqual(longest, 6)
        self.assertEqual(active_30, 10)

    def test_keeps_streak_alive_when_last_submission_was_yesterday(self):
        cal = _calendar_for_days(self.TODAY, [1, 2, 3])
        current, longest, active_30 = calculate_streak_stats(cal, self.TODAY)
        self.assertEqual(current, 3)
        self.assertEqual(longest, 3)
        self.assertEqual(active_30, 3)

    def test_resets_current_streak_when_gap_is_two_or_more_days(self):
        cal = _calendar_for_days(self.TODAY, [2, 3, 4, 5])
        current, longest, active_30 = calculate_streak_stats(cal, self.TODAY)
        self.assertEqual(current, 0)
        self.assertEqual(longest, 4)
        self.assertEqual(active_30, 4)


class StreakEndpointTests(TestCase):
    TODAY = date(2026, 12, 29)

    def test_refresh_populates_streaks_and_simplified_orders_by_streak(self):
        client = APIClient()
        client.force_authenticate(get_user_model().objects.create(username="bot"))
        channel = Channel.objects.create(chat_id="-100777")

        calendars = {
            "alice": _calendar_for_days(self.TODAY, [0, 1, 2, 3, 4]),
            "bob": _calendar_for_days(self.TODAY, [0, 1, 10, 11, 12, 13, 14, 15]),
        }

        def fake_fetch(username):
            solved = type("Solved", (), {"cumulative": 10.0})
            obj = type(
                "FakeData",
                (),
                {
                    "solved": 50,
                    "computed": type("Computed", (), {"problemsSolved": solved})(),
                    "submissionCalendar": calendars[username],
                    "toJSON": lambda self: {"profile": {"userAvatar": ""}},
                },
            )()
            return obj

        with (
            patch(
                "leetcode.services.LeetcodeService.get_data_from_username",
                side_effect=fake_fetch,
            ),
            patch("leetcode.utils.datetime") as mock_dt,
        ):
            mock_dt.now.return_value = datetime(
                2026, 12, 29, 12, 0, tzinfo=timezone.utc
            )
            mock_dt.fromtimestamp.side_effect = datetime.fromtimestamp

            bob = User.objects.create(username="bob")
            alice = User.objects.create(username="alice")
            ChannelUser.objects.create(channel=channel, user=bob)
            ChannelUser.objects.create(channel=channel, user=alice)

        response = client.get(
            "/api/v1/channels/-100777/users/simplified/"
            "?ordering=-user__current_streak,-user__longest_streak,-user__solved"
        )
        self.assertEqual(response.status_code, 200)
        results = response.data["results"]
        self.assertEqual([r["user"]["username"] for r in results], ["alice", "bob"])
        self.assertEqual(results[0]["user"]["current_streak"], 5)
        self.assertEqual(results[0]["user"]["longest_streak"], 5)
        self.assertEqual(results[0]["user"]["active_days_last_30"], 5)
        self.assertEqual(results[1]["user"]["current_streak"], 2)
        self.assertEqual(results[1]["user"]["longest_streak"], 6)
        self.assertEqual(results[1]["user"]["active_days_last_30"], 8)
