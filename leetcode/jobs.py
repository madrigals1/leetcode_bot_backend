import json

from leetcode.graphql.service import LeetcodeService


def refresh_users_from_leetcode():
    from user.models import User

    for index, user in enumerate(User.objects.all().order_by("created_at")):
        leetcode_data = LeetcodeService.get_data_from_username(user.username)
        user.data = json.dumps(leetcode_data.toJSON())
        user.save()
        print(f"> {index + 1} refreshed user", user.username)
