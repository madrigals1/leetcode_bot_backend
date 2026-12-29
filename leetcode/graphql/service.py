import logging

from config import constants
from leetcode.graphql.contexts import (
    get_contest_ranking_context,
    get_recent_submission_list_context,
    get_user_profile_context,
)
from leetcode.graphql.exceptions import LeetcodeUnknownException
from leetcode.graphql.models import (
    Contest,
    RecentSubmissionList,
    User,
    UserComputedData,
    UserProfile,
)
from leetcode.graphql.query import query
from leetcode.utils import convert_submissions, getProblemsSolved

logger = logging.getLogger(__name__)


class LeetcodeService:
    @staticmethod
    def get_data_from_username(username: str) -> User:
        user_data_dict = query(get_user_profile_context(username))
        user_data = UserProfile(**user_data_dict)

        if not user_data or not user_data.matchedUser:
            return User.NotFound()

        # Submission
        converted_submission_data = []
        try:
            submission_data_dict = query(get_recent_submission_list_context(username))
            submission_data = RecentSubmissionList(**submission_data_dict)
            converted_submission_data = convert_submissions(submission_data)
        except LeetcodeUnknownException as e:
            logger.warning("Submissions fetch failed for user %s: %s", username, e)

        # Contest
        contest_data_dict = query(get_contest_ranking_context(username))
        contest_data = Contest(**contest_data_dict)

        # Solved Problems
        matched_user = user_data.matchedUser
        problems_solved = getProblemsSolved(matched_user.submitStats.acSubmissionNum)

        return User(
            exists=True,
            name=matched_user.profile.realName,
            link=f"{constants.LEETCODE_URL}/{username}/",
            username=username,
            solved=matched_user.submitStats.acSubmissionNum[0].count or 0,
            all=user_data.allQuestionsCount[0].count or 0,
            profile=matched_user.profile,
            contributions=matched_user.contributions,
            contestData=contest_data,
            submitStats=user_data.matchedUser.submitStats,
            languageStats=user_data.matchedUser.languageProblemCount,
            submissionCalendar=matched_user.submissionCalendar,
            computed=UserComputedData(
                submissions=converted_submission_data,
                problemsSolved=problems_solved,
            ),
        )
