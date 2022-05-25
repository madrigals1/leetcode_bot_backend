from datetime import datetime

import pytz
from apscheduler.schedulers.background import BackgroundScheduler
from django_apscheduler.jobstores import DjangoJobStore

from config import constants
from leetcode.jobs import refresh_users_from_leetcode


def start_jobs():
    scheduler = BackgroundScheduler(timezone="Asia/Almaty")
    scheduler.add_jobstore(DjangoJobStore(), "default")

    # Set cron to runs every 15 min.
    cron_timer = {"month": "*", "day": "*", "hour": "*", "minute": "*/15"}

    refresh_users_from_leetcode_kwargs = {
        "func": refresh_users_from_leetcode,
        "trigger": "cron",
        **cron_timer,
        "id": "refresh_users_from_leetcode",
        "replace_existing": True,
    }

    if constants.SCHEDULER_RUN_IMMEDIATE:
        refresh_users_from_leetcode_kwargs["next_run_time"] = datetime.now(tz=pytz.UTC)

    # Add our task to scheduler.
    scheduler.add_job(**refresh_users_from_leetcode_kwargs)

    # And finally start.
    scheduler.start()
