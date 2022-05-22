from collections import defaultdict
from typing import Dict, List

from config import constants

from .graphql.models import (
    RecentSubmissionList,
    SubmissionData,
    SubmissionsCountNode,
    UserProblemsSolvedData,
)


def convert_submissions(data: RecentSubmissionList) -> List[SubmissionData]:
    return [
        SubmissionData(
            link=f"{constants.LEETCODE_URL}/problems/{submission.titleSlug}/",
            status=constants.SUBMISSION_STATUS_MAP[submission.statusDisplay],
            language=[
                language.verboseName
                for language in data.languageList
                if language.name == submission.lang
            ][0],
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
    problem_count_by_difficulty: Dict[str, int] = defaultdict(int)

    for submission in submissions:
        problem_count_by_difficulty[submission.difficulty] += 1

    cumulative_solved_count = calculateCml(
        problem_count_by_difficulty["Easy"],
        problem_count_by_difficulty["Medium"],
        problem_count_by_difficulty["Hard"],
    )

    return UserProblemsSolvedData(
        easy=problem_count_by_difficulty["Easy"],
        medium=problem_count_by_difficulty["Medium"],
        hard=problem_count_by_difficulty["Hard"],
        all=len(submissions),
        cumulative=cumulative_solved_count,
    )
