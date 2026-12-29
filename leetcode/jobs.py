import logging
from datetime import datetime

import requests
from django.utils.timezone import make_aware

from channel.models import Channel
from config import constants
from contest import types
from contest.models import Contest, ContestNotification
from daily_stats.services import update_cached_solved_stats
from leetcode.graphql.exceptions import (
    LeetcodeUnknownException,
    LeetcodeUserDoesNotExist,
)
from leetcode.services import refresh_user
from subscription import types as subscription_types
from subscription.models import Subscription
from user.models import UserTrack
from utils.decorators import timelogger

logger = logging.getLogger(__name__)


@timelogger("LeetCode Refresh")
def refresh_users_from_leetcode():
    from user.models import User

    def delete_user_and_tracks(user):
        UserTrack.objects.filter(leetcode_username=user.username).delete()
        user.delete()

    users = User.objects.only("username").order_by("updated_at")

    orphaned = users.filter(channel_users__isnull=True)
    for user in orphaned:
        logger.warning("User %s has no channels, deleting", user.username)
        delete_user_and_tracks(user)

    empty_channels = Channel.objects.filter(channel_users__isnull=True)
    for channel in empty_channels:
        logger.warning("Channel %s has no users, deleting", channel.chat_id)
        UserTrack.objects.filter(chat_id=channel.chat_id).delete()
        channel.delete()

    users = users.filter(channel_users__isnull=False).distinct()

    for index, user in enumerate(users):
        try:
            user = refresh_user(user, index, update_cached_stats=False)
        except LeetcodeUserDoesNotExist:
            logger.warning(
                "User %s does not exist on LeetCode, deleting", user.username
            )
            delete_user_and_tracks(user)
            continue
        except LeetcodeUnknownException:
            logger.warning("Leetcode exception when refreshing user %s", user.username)
            continue

    update_cached_solved_stats()


@timelogger("Kontests Refresh")
def refresh_kontests():
    time_format_1 = "%Y-%m-%dT%H:%M:%S.%fZ"
    time_format_2 = "%Y-%m-%d %H:%M:%S UTC"
    kontest_sites = [types.CONTEST__SITE__CODEFORCES, types.CONTEST__SITE__LEETCODE]

    def convert_date(datetime_str):
        time_format = time_format_2 if " " in datetime_str else time_format_1
        return make_aware(datetime.strptime(datetime_str, time_format))

    response = requests.get(
        url=f"{constants.KONTESTS_URL}/all",
        timeout=constants.HTTP_REQUEST_TIMEOUT,
    )
    response.raise_for_status()

    for contest_data in response.json():
        site = contest_data["site"].replace(" ", "")
        if site not in kontest_sites:
            continue

        name = contest_data["name"]
        start_time = convert_date(contest_data["start_time"])
        end_time = convert_date(contest_data["end_time"])
        in_24_hours = False if contest_data["in_24_hours"] == "No" else True

        # Create Contest
        contest, is_created = Contest.objects.get_or_create(
            name=name,
            start_time=start_time,
            defaults={
                "contest_url": contest_data["url"],
                "end_time": end_time,
                "duration": contest_data["duration"],
                "site": contest_data["site"],
                "in_24_hours": in_24_hours,
                "status": contest_data["status"],
            },
        )

        if is_created:
            logger.info("New '%s' Contest - %s at %s was added", site, name, start_time)
        else:
            logger.info(
                "'%s' Contest - %s at %s already exists", site, name, start_time
            )

        # Create notifications for Each Subscription
        for subscription in Subscription.objects.filter(
            type=subscription_types.SUBSCRIPTION__TYPE__CONTEST
        ).only("id"):
            ContestNotification.objects.get_or_create(
                contest_id=contest.id,
                subscription_id=subscription.id,
                defaults={"is_notified": False},
            )
