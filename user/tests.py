from unittest.mock import patch

from django.core.cache import cache
from django.test import SimpleTestCase
from rest_framework.test import APIClient

from meta.throttling import AuthRateThrottle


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
