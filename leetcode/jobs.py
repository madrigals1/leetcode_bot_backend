from datetime import datetime

from leetcode.graphql.exceptions import LeetcodeUserDoesNotExist
from leetcode.services import refresh_user


def refresh_users_from_leetcode():
    print(">>> Refresh started at", datetime.now())

    from user.models import User

    users = User.objects.only("username").order_by("created_at")

    for index, user in enumerate(users):
        try:
            user = refresh_user(user, index)
        except LeetcodeUserDoesNotExist:
            continue

    print(">>> Refresh finished at", datetime.now())
