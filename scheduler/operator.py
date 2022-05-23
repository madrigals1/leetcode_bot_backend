from datetime import datetime

import pytz
from apscheduler.schedulers.background import BackgroundScheduler
from django_apscheduler.jobstores import DjangoJobStore, register_events

from leetcode.jobs import refresh_users_from_leetcode


def start():
    scheduler = BackgroundScheduler()
    scheduler.add_jobstore(DjangoJobStore(), "djangojobstore")
    register_events(scheduler)

    @scheduler.scheduled_job(
        "interval",
        minutes=15,
        name="auto_refresh_users_from_leetcode",
        next_run_time=datetime.now(tz=pytz.UTC),
    )
    def auto_refresh_users_from_leetcode():
        refresh_users_from_leetcode()

    scheduler.start()
    print("Scheduler started!")
