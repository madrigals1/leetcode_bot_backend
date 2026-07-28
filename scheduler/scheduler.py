import logging

from apscheduler.schedulers.background import BackgroundScheduler
from django.utils import timezone
from django_apscheduler.jobstores import DjangoJobStore

from config import constants
from contest.jobs import notify_nearest_contests
from leetcode.jobs import refresh_kontests, refresh_users_from_leetcode

logger = logging.getLogger(__name__)

KONTESTS_JOB_IDS = ["refresh_kontests", "notify_nearest_contests"]


def start_jobs():
    logger.info(
        "SCHEDULER_IS_KONTESTS_ACTIVE=%s", constants.SCHEDULER_IS_KONTESTS_ACTIVE
    )
    scheduler = BackgroundScheduler(timezone="Asia/Almaty")
    scheduler.add_jobstore(DjangoJobStore(), "default")

    _15_minute_timer = {"month": "*", "day": "*", "hour": "*", "minute": "*/15"}
    _1_hour_timer = {"month": "*", "day": "*", "hour": "*/1"}
    _1_day_timer = {"month": "*", "day": "*", "hour": "8", "minute": "0"}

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

    notify_nearest_contests_kwargs = {
        "func": notify_nearest_contests,
        "trigger": "cron",
        **_1_day_timer,
        "id": "notify_nearest_contests",
        "replace_existing": True,
    }

    if constants.SCHEDULER_RUN_IMMEDIATE:
        refresh_users_from_leetcode_kwargs["next_run_time"] = timezone.now()
        if constants.SCHEDULER_IS_KONTESTS_ACTIVE:
            refresh_kontests_kwargs["next_run_time"] = timezone.now()
            notify_nearest_contests_kwargs["next_run_time"] = timezone.now()

    # Add tasks to Scheduler
    scheduler.add_job(**refresh_users_from_leetcode_kwargs)
    if constants.SCHEDULER_IS_KONTESTS_ACTIVE:
        scheduler.add_job(**refresh_kontests_kwargs)
        scheduler.add_job(**notify_nearest_contests_kwargs)
    else:
        for job_id in KONTESTS_JOB_IDS:
            try:
                scheduler.remove_job(job_id, jobstore="default")
                logger.info("Removed persisted job %s", job_id)
            except Exception:
                pass

    # And finally start.
    scheduler.start()
