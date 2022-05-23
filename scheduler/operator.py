from apscheduler.schedulers.background import BackgroundScheduler
from django_apscheduler.jobstores import DjangoJobStore, register_events

from config import constants
from leetcode.jobs import refresh_users_from_leetcode


def start():
    scheduler = BackgroundScheduler()
    scheduler.add_jobstore(DjangoJobStore(), "djangojobstore")
    register_events(scheduler)

    @scheduler.scheduled_job(
        "interval",
        minutes=constants.LEETCODE_REFRESH_TIME,
        name="auto_refresh_users_from_leetcode",
    )
    def auto_refresh_users_from_leetcode():
        refresh_users_from_leetcode()

    scheduler.start()
    print("Scheduler started!")
