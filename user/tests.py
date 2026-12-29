import json
from datetime import date, datetime, timedelta, timezone
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import SimpleTestCase, TestCase
from rest_framework.test import APIClient

from channel.models import Channel, ChannelUser
from leetcode.utils import calculate_active_days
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


class CalculateActiveDaysTests(SimpleTestCase):
    TODAY = date(2026, 12, 29)

    def test_handles_empty_and_invalid_calendars(self):
        self.assertEqual(calculate_active_days("", today=self.TODAY), 0)
        self.assertEqual(calculate_active_days(None, today=self.TODAY), 0)
        self.assertEqual(calculate_active_days("not-json", today=self.TODAY), 0)
        self.assertEqual(calculate_active_days("[]", today=self.TODAY), 0)
        self.assertEqual(calculate_active_days("{}", today=self.TODAY), 0)

    def test_counts_only_days_within_last_90_days(self):
        cal = _calendar_for_days(self.TODAY, [0, 1, 30, 89, 90, 120])
        self.assertEqual(calculate_active_days(cal, days=90, today=self.TODAY), 4)


class ActiveDaysEndpointTests(TestCase):
    TODAY = date(2026, 12, 29)

    def test_refresh_populates_active_days_last_90(self):
        client = APIClient()
        client.force_authenticate(get_user_model().objects.create(username="bot"))
        channel = Channel.objects.create(chat_id="-100777")

        cal = _calendar_for_days(self.TODAY, [0, 5, 45, 89, 95])

        def fake_fetch(_username):
            solved = type("Solved", (), {"cumulative": 10.0})
            return type(
                "FakeData",
                (),
                {
                    "solved": 50,
                    "computed": type("Computed", (), {"problemsSolved": solved})(),
                    "submissionCalendar": cal,
                    "toJSON": lambda self: {"profile": {"userAvatar": ""}},
                },
            )()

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

            alice = User.objects.create(username="alice")
            ChannelUser.objects.create(channel=channel, user=alice)

        response = client.get("/api/v1/channels/-100777/users/alice/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["user"]["active_days_last_90"], 4)
