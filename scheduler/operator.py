from datetime import datetime

import pytz
from apscheduler.schedulers.background import BackgroundScheduler
from django_apscheduler.jobstores import DjangoJobStore, register_events

from config import constants
from leetcode.jobs import refresh_users_from_leetcode


def start():
    scheduler = BackgroundScheduler()
    scheduler.add_jobstore(DjangoJobStore(), "djangojobstore")
    register_events(scheduler)

    kwargs = {
        "trigger": "interval",
        "minutes": constants.LEETCODE_REFRESH_TIME_IN_MINUTES,
        "name": "auto_refresh_users_from_leetcode",
    }

    if constants.SCHEDULER_RUN_IMMEDIATE:
        kwargs["next_run_time"] = datetime.now(tz=pytz.UTC)

    @scheduler.scheduled_job(**kwargs)
    def auto_refresh_users_from_leetcode():
        refresh_users_from_leetcode()

    scheduler.start()
    print("Scheduler started!")
