from leetcode.graphql.service import LeetcodeService


def refresh_user(user, index: int = 0, should_save: bool = True):
    leetcode_data = LeetcodeService.get_data_from_username(user.username)

    user.data = leetcode_data.toJSON()
    user.solved = leetcode_data.solved
    user.solved_cml = leetcode_data.computed.problemsSolved.cumulative

    if should_save:
        user.save()
        print(f">>> {index + 1} Refreshed user", user.username)

    return user
