from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from channel.models import Channel, ChannelUser
from leetcode.graphql.exceptions import LeetcodeUserDoesNotExist
from leetcode.jobs import refresh_users_from_leetcode
from user.models import User, UserTrack

CHAT = "-100123"
OTHER_CHAT = "-100456"


class FakeLeetcodeData:
    solved = 100

    def __init__(self, username):
        solved = type("Solved", (), {"cumulative": 50.0})
        self.computed = type("Computed", (), {"problemsSolved": solved})()

    def toJSON(self):
        return {"profile": {"userAvatar": ""}}


def fake_leetcode_data(username):
    return FakeLeetcodeData(username)


class TrackRemovalCascadeTest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.client.force_authenticate(get_user_model().objects.create(username="bot"))
        self.patcher = patch(
            "leetcode.services.LeetcodeService.get_data_from_username",
            side_effect=fake_leetcode_data,
        )
        self.patcher.start()
        self.addCleanup(self.patcher.stop)

    def add_to_channel(self, username, chat_id=CHAT):
        return self.client.post(
            "/api/v1/users/add-to-channel/",
            {"username": username, "chat_id": chat_id},
            format="json",
        )

    def remove_from_channel(self, username, chat_id=CHAT):
        return self.client.post(
            "/api/v1/users/remove-from-channel/",
            {"username": username, "chat_id": chat_id},
            format="json",
        )

    def track(self, leetcode_username, chat_id=CHAT, telegram_username="tguser"):
        return self.client.post(
            f"/api/v1/channels/{chat_id}/users/track/",
            {
                "telegram_username": telegram_username,
                "leetcode_username": leetcode_username,
            },
            format="json",
        )

    def test_removal_deletes_tracks_of_that_channel_only(self):
        self.add_to_channel("user1")
        self.track("user1")
        self.add_to_channel("user1", chat_id=OTHER_CHAT)
        self.track("user1", chat_id=OTHER_CHAT, telegram_username="tguser2")

        response = self.remove_from_channel("user1")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["tracks_removed"], 1)
        self.assertEqual(
            list(UserTrack.objects.values_list("chat_id", "leetcode_username")),
            [(OTHER_CHAT, "user1")],
        )

    def test_user_can_be_retracked_after_removal(self):
        self.add_to_channel("user1")
        self.track("user1")
        self.remove_from_channel("user1")

        response = self.track("user1")

        self.assertEqual(response.status_code, 201)
        self.assertTrue(response.data["track_created"])
        self.assertTrue(
            ChannelUser.objects.filter(
                channel__chat_id=CHAT, user__username="user1"
            ).exists()
        )

        rank = self.client.post(
            f"/api/v1/channels/{CHAT}/users/rank/",
            {"telegram_username": "tguser"},
            format="json",
        )
        self.assertEqual(rank.status_code, 200)
        self.assertEqual(rank.data["leetcode_username"], "user1")

    def test_refresh_job_deletes_tracks_of_orphans_and_empty_channels(self):
        self.add_to_channel("user1")
        self.track("user1")
        self.add_to_channel("user1", chat_id=OTHER_CHAT)
        self.track("user1", chat_id=OTHER_CHAT, telegram_username="tguser2")

        self.remove_from_channel("user1")
        refresh_users_from_leetcode()

        self.assertFalse(Channel.objects.filter(chat_id=CHAT).exists())
        self.assertTrue(User.objects.filter(username="user1").exists())
        self.assertEqual(
            list(UserTrack.objects.values_list("chat_id", "leetcode_username")),
            [(OTHER_CHAT, "user1")],
        )

    def test_refresh_job_deletes_tracks_when_user_is_gone_from_leetcode(self):
        self.add_to_channel("user1")
        self.track("user1")

        with patch(
            "leetcode.services.LeetcodeService.get_data_from_username",
            side_effect=LeetcodeUserDoesNotExist("Username does not exist."),
        ):
            refresh_users_from_leetcode()

        self.assertFalse(User.objects.filter(username="user1").exists())
        self.assertFalse(UserTrack.objects.filter(leetcode_username="user1").exists())
        self.assertEqual(UserTrack.objects.count(), 0)
        # Empty channels are reaped before the deletion loop, so the channel
        # lingers until the next run.
        refresh_users_from_leetcode()
        self.assertFalse(Channel.objects.filter(chat_id=CHAT).exists())
