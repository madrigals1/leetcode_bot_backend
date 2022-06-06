from datetime import datetime

import pytz
from apscheduler.schedulers.background import BackgroundScheduler
from django_apscheduler.jobstores import DjangoJobStore

from config import constants
from leetcode.jobs import refresh_kontests, refresh_users_from_leetcode


def start_jobs():
    scheduler = BackgroundScheduler(timezone="Asia/Almaty")
    scheduler.add_jobstore(DjangoJobStore(), "default")

    _15_minute_timer = {"month": "*", "day": "*", "hour": "*", "minute": "*/15"}
    _1_hour_timer = {"month": "*", "day": "*", "hour": "*/1"}

    refresh_users_from_leetcode_kwargs = {
        "func": refresh_users_from_leetcode,
        "trigger": "cron",
        **_15_minute_timer,
        "id": "refresh_users_from_leetcode",
        "replace_existing": True,
    }

    refresh_kontests_kwargs = {
        "func": refresh_kontests,
        "trigger": "cron",
        **_1_hour_timer,
        "id": "refresh_kontests",
        "replace_existing": True,
    }

    if constants.SCHEDULER_RUN_IMMEDIATE:
        refresh_users_from_leetcode_kwargs["next_run_time"] = datetime.now(tz=pytz.UTC)
        refresh_kontests_kwargs["next_run_time"] = datetime.now(tz=pytz.UTC)

    # Add tasks to Scheduler
    scheduler.add_job(**refresh_users_from_leetcode_kwargs)
    scheduler.add_job(**refresh_kontests_kwargs)

    # And finally start.
    scheduler.start()
