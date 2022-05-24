from leetcode.graphql.exceptions import (
    LeetcodeUnknownException,
    LeetcodeUserDoesNotExist,
)


def handle_errors(errors):

    for error in errors:
        if error["message"] == "That user does not exist.":
            raise LeetcodeUserDoesNotExist(error["message"])
        raise LeetcodeUnknownException(error["message"])
