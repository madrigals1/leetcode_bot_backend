import logging

from leetcode.graphql.service import LeetcodeService

logger = logging.getLogger(__name__)


def refresh_user(user, index: int = 0, should_save: bool = True):
    leetcode_data = LeetcodeService.get_data_from_username(user.username)

    user.data = leetcode_data.toJSON()
    user.solved = leetcode_data.solved
    user.solved_cml = leetcode_data.computed.problemsSolved.cumulative

    if should_save:
        user.save(update_fields=["data", "solved", "solved_cml", "updated_at"])
        logger.info("%d Refreshed user %s", index + 1, user.username)

    return user
