import json
from datetime import date, datetime, timedelta, timezone
from typing import List, Optional, Tuple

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


def calculate_streak_stats(
    submission_calendar: Optional[str],
    today: Optional[date] = None,
) -> Tuple[int, int, int]:
    """Compute (current_streak, longest_streak, active_days_last_30) from LeetCode's
    submissionCalendar JSON string (UTC midnight Unix timestamp -> submission count).
    """
    if not submission_calendar:
        return (0, 0, 0)

    try:
        raw = json.loads(submission_calendar)
    except (TypeError, ValueError):
        return (0, 0, 0)

    if not isinstance(raw, dict):
        return (0, 0, 0)

    active_dates = set()
    for ts_str, count in raw.items():
        try:
            if int(count) > 0:
                day = datetime.fromtimestamp(int(ts_str), tz=timezone.utc).date()
                active_dates.add(day)
        except (TypeError, ValueError, OSError):
            continue

    if not active_dates:
        return (0, 0, 0)

    ref_today = today or datetime.now(timezone.utc).date()

    # Current streak stays alive if the user submitted today OR yesterday
    cursor = ref_today
    if cursor not in active_dates:
        cursor = ref_today - timedelta(days=1)

    current_streak = 0
    while cursor in active_dates:
        current_streak += 1
        cursor -= timedelta(days=1)

    # Longest consecutive run in the calendar
    sorted_dates = sorted(active_dates)
    longest_streak = 1
    run = 1
    for i in range(1, len(sorted_dates)):
        if sorted_dates[i] == sorted_dates[i - 1] + timedelta(days=1):
            run += 1
            if run > longest_streak:
                longest_streak = run
        else:
            run = 1

    cutoff_30 = ref_today - timedelta(days=29)
    active_days_last_30 = sum(1 for d in active_dates if cutoff_30 <= d <= ref_today)

    return (current_streak, longest_streak, active_days_last_30)
