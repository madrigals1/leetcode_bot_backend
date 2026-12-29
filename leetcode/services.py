import logging

from daily_stats.services import (
    SOLVED_WINDOW_FIELD_NAMES,
    update_cached_solved_stats,
)
from leetcode.graphql.service import LeetcodeService
from leetcode.utils import calculate_streak_stats

logger = logging.getLogger(__name__)


def refresh_user(
    user,
    index: int = 0,
    should_save: bool = True,
    update_cached_stats: bool = True,
):
    leetcode_data = LeetcodeService.get_data_from_username(user.username)
    calendar = getattr(leetcode_data, "submissionCalendar", "") or ""
    current_streak, longest_streak, active_days_last_30 = calculate_streak_stats(
        calendar
    )

    user.data = leetcode_data.toJSON()
    user.solved = leetcode_data.solved
    user.solved_cml = leetcode_data.computed.problemsSolved.cumulative
    user.current_streak = current_streak
    user.longest_streak = longest_streak
    user.active_days_last_30 = active_days_last_30

    if should_save:
        user.save(
            update_fields=[
                "data",
                "solved",
                "solved_cml",
                "current_streak",
                "longest_streak",
                "active_days_last_30",
                "updated_at",
            ]
        )
        logger.info("%d Refreshed user %s", index + 1, user.username)
        if update_cached_stats and user.pk is not None:
            update_cached_solved_stats(user_ids=[user.pk])
            user.refresh_from_db(fields=SOLVED_WINDOW_FIELD_NAMES)

    return user
