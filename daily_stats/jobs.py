import logging
from datetime import timedelta

from django.utils import timezone

from channel.models import Channel
from daily_stats import types
from daily_stats.models import DailyStat
from daily_stats.services import update_cached_solved_stats
from user.models import User
from utils.decorators import timelogger

logger = logging.getLogger(__name__)


@timelogger("Daily Stats Snapshot")
def create_daily_statistics():
    today = timezone.localdate()

    users = list(
        User.objects.filter(channel_users__isnull=False)
        .only("id", "username", "solved", "solved_cml")
        .distinct()
    )

    placements = _get_placements()

    for user in users:
        DailyStat.objects.update_or_create(
            user=user,
            date=today,
            defaults={
                "solved": user.solved,
                "solved_cml": user.solved_cml,
                "placements": placements.get(user.id, {}),
            },
        )

    cutoff = today - timedelta(days=types.RETENTION__DAYS)
    deleted_stats, _ = DailyStat.objects.filter(date__lt=cutoff).delete()

    logger.info(
        "Statistics of %d users for %s created, %d rows older than %s deleted",
        len(users),
        today,
        deleted_stats,
        cutoff,
    )

    update_cached_solved_stats()


@timelogger("Cached Solved Stats Update")
def update_users_cached_solved_stats():
    update_cached_solved_stats()


def _get_placements():
    """Position of every user in every channel they belong to, keyed by user id

    Uses the same ordering as the channel leaderboard, so the placement matches
    the one reported by the rank endpoint.
    """
    placements = {}

    channels = Channel.objects.filter(channel_users__isnull=False)
    for channel in channels:
        channel_users = User.objects.filter(channel_users__channel=channel).order_by(
            "-solved", "username"
        )
        for index, user in enumerate(channel_users):
            placements.setdefault(user.id, {})[channel.chat_id] = index + 1

    return placements
