import logging

from daily_stats.services import (
    SOLVED_WINDOW_FIELD_NAMES,
    update_cached_solved_stats,
)
from leetcode.graphql.service import LeetcodeService
from leetcode.utils import calculate_active_days

logger = logging.getLogger(__name__)


def refresh_user(
    user,
    index: int = 0,
    should_save: bool = True,
    update_cached_stats: bool = True,
):
    leetcode_data = LeetcodeService.get_data_from_username(user.username)
    calendar = getattr(leetcode_data, "submissionCalendar", "") or ""

    user.data = leetcode_data.toJSON()
    user.solved = leetcode_data.solved
    user.solved_cml = leetcode_data.computed.problemsSolved.cumulative
    user.active_days_last_90 = calculate_active_days(calendar, days=90)

    if should_save:
        user.save(
            update_fields=[
                "data",
                "solved",
                "solved_cml",
                "active_days_last_90",
                "updated_at",
            ]
        )
        logger.info("%d Refreshed user %s", index + 1, user.username)
        if update_cached_stats and user.pk is not None:
            update_cached_solved_stats(user_ids=[user.pk])
            user.refresh_from_db(fields=SOLVED_WINDOW_FIELD_NAMES)

    return user
