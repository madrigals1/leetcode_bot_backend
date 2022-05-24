import json

from leetcode import LeetcodeService


def refresh_users_from_leetcode():
    from user.models import User

    users = User.objects.only("username").order_by("created_at")

    for index, user in enumerate(users):
        leetcode_data = LeetcodeService.get_data_from_username(user.username)
        user.data = leetcode_data.toJSON()
        user.solved = leetcode_data.solved
        user.save()
        print(f"> {index + 1} refreshed user", user.username)
