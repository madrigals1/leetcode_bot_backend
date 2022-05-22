from config import constants
from leetcode.graphql.contexts import (
    get_contest_ranking_context,
    get_recent_submission_list_context,
    get_user_profile_context,
)
from leetcode.graphql.query import query
from leetcode.utils import convert_submissions, getProblemsSolved

from .models import Contest, SubmissionData, User, UserComputedData, UserProfile


class LeetcodeService:
    @staticmethod
    def get_data_from_username(username: str) -> User:
        user_data: UserProfile = query(get_user_profile_context(username))

        if not user_data or not user_data.matchedUser:
            return User.NotFound()

        # Submission
        submission_data: SubmissionData = query(
            get_recent_submission_list_context(username)
        )
        converted_submission_data = convert_submissions(submission_data)

        # Contest
        contest_data: Contest = query(get_contest_ranking_context(username))

        # Solved Problems
        problems_solved = getProblemsSolved()

        return User(
            exists=True,
            name=user_data.matchedUser.profile.realName,
            link=f"{constants.LEETCODE_URL}/${username}/",
            username=username,
            solved=user_data.matchedUser.submitStats.acSubmissionNum[0].count,
            all=user_data.allQuestionsCount[0].count,
            profile=user_data.matchedUser.profile,
            contributions=user_data.matchedUser.contributions,
            contestData=contest_data,
            submitStats=user_data.matchedUser.submitStats,
            computed=UserComputedData(
                submissions=converted_submission_data,
                problemsSolved=problems_solved,
            ),
        )
