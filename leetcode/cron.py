import json
import os
from datetime import datetime

import django
import pytz
from apscheduler.schedulers.background import BackgroundScheduler

from leetcode.graphql.service import LeetcodeService


def refresh_users_from_leetcode():
    from user.models import User

    for index, user in enumerate(User.objects.all().order_by("created_at")):
        leetcode_data = LeetcodeService.get_data_from_username(user.username)
        user.data = json.dumps(leetcode_data.toJSON())
        user.save()
        print(f"> {index + 1} refreshed user", user.username)


def start_scheduler() -> None:
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    django.setup()

    scheduler = BackgroundScheduler()
    scheduler.start()
    scheduler.add_job(
        refresh_users_from_leetcode,
        "interval",
        seconds=900,
        id="refresh_users_from_leetcode",
        next_run_time=datetime.now(tz=pytz.UTC),
    )
