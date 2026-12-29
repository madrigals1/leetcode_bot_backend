import json
from datetime import date, datetime, timedelta, timezone
from typing import List, Optional

from config import constants
from leetcode.graphql.models import (
    RecentSubmissionList,
    SubmissionData,
    SubmissionsCountNode,
    UserProblemsSolvedData,
)


def convert_submissions(data: RecentSubmissionList) -> List[SubmissionData]:
    language_map = {
        language.name: language.verboseName for language in data.languageList
    }

    return [
        SubmissionData(
            link=f"{constants.LEETCODE_URL}/problems/{submission.titleSlug}/",
            status=constants.SUBMISSION_STATUS_MAP.get(
                submission.statusDisplay, "Unknown status"
            ),
            language=language_map[submission.lang],
            name=submission.title,
            time=f"{submission.time} ago",
            memory=submission.memory,
            runtime=submission.runtime,
        )
        for submission in data.recentSubmissionList
    ]


def calculateCml(
    easySolvedCount: float,
    mediumSolvedCount: float,
    hardSolvedCount: float,
) -> float:
    Cumulative = constants.Cumulative
    return (
        (easySolvedCount * Cumulative.EASY_POINTS)
        + (mediumSolvedCount * Cumulative.MEDIUM_POINTS)
        + (hardSolvedCount * Cumulative.HARD_POINTS)
    )


def getProblemsSolved(
    submissions: List[SubmissionsCountNode],
) -> UserProblemsSolvedData:
    problem_count_by_difficulty = {
        submission.difficulty: submission.count for submission in submissions
    }

    cumulative_solved_count = calculateCml(
        problem_count_by_difficulty["Easy"],
        problem_count_by_difficulty["Medium"],
        problem_count_by_difficulty["Hard"],
    )

    return UserProblemsSolvedData(
        easy=problem_count_by_difficulty["Easy"],
        medium=problem_count_by_difficulty["Medium"],
        hard=problem_count_by_difficulty["Hard"],
        all=problem_count_by_difficulty["All"],
        cumulative=cumulative_solved_count,
    )


def calculate_active_days(
    submission_calendar: Optional[str],
    days: int = 90,
    today: Optional[date] = None,
) -> int:
    """Count distinct active submission days in the last `days` calendar days
    from LeetCode's submissionCalendar JSON string.
    """
    if not submission_calendar or days <= 0:
        return 0

    try:
        raw = json.loads(submission_calendar)
    except (TypeError, ValueError):
        return 0

    if not isinstance(raw, dict):
        return 0

    ref_today = today or datetime.now(timezone.utc).date()
    cutoff = ref_today - timedelta(days=days - 1)

    active_dates = set()
    for ts_str, count in raw.items():
        try:
            if int(count) > 0:
                day = datetime.fromtimestamp(int(ts_str), tz=timezone.utc).date()
                if cutoff <= day <= ref_today:
                    active_dates.add(day)
        except (TypeError, ValueError, OSError):
            continue

    return len(active_dates)
