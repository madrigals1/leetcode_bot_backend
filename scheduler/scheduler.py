import logging

from apscheduler.schedulers.background import BackgroundScheduler
from django.utils import timezone
from django_apscheduler.jobstores import DjangoJobStore

from config import constants
from contest.jobs import notify_nearest_contests
from daily_stats.jobs import (
    create_daily_statistics,
    update_users_cached_solved_stats,
)
from leetcode.jobs import refresh_kontests, refresh_users_from_leetcode

logger = logging.getLogger(__name__)


def _remove_job_safe(scheduler, job_id):
    from django_apscheduler.models import DjangoJob, DjangoJobExecution

    deleted_count, _ = DjangoJobExecution.objects.filter(job_id=job_id).delete()
    if deleted_count:
        logger.info("Deleted %s execution(s) for job %s", deleted_count, job_id)
    try:
        scheduler.remove_job(job_id, jobstore="default")
        logger.info("Removed job %s", job_id)
    except Exception:
        DjangoJob.objects.filter(id=job_id).delete()
        logger.info("Force-removed job %s via ORM", job_id)


def start_jobs():
    scheduler = BackgroundScheduler(timezone="Asia/Almaty")
    scheduler.add_jobstore(DjangoJobStore(), "default")

    _30_minute_timer = {"month": "*", "day": "*", "hour": "*", "minute": "*/30"}
    _1_hour_timer = {"month": "*", "day": "*", "hour": "*/1"}
    _1_day_timer = {"month": "*", "day": "*", "hour": "8", "minute": "0"}
    _statistics_timer = {"month": "*", "day": "*", "hour": "9", "minute": "0"}

    refresh_users_from_leetcode_kwargs = {
        "func": refresh_users_from_leetcode,
        "trigger": "cron",
        **_30_minute_timer,
        "id": "refresh_users_from_leetcode",
        "replace_existing": True,
    }

    update_users_cached_solved_stats_kwargs = {
        "func": update_users_cached_solved_stats,
        "trigger": "cron",
        **_30_minute_timer,
        "id": "update_users_cached_solved_stats",
        "replace_existing": True,
    }

    create_daily_statistics_kwargs = {
        "func": create_daily_statistics,
        "trigger": "cron",
        **_statistics_timer,
        "id": "create_daily_statistics",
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
        update_users_cached_solved_stats_kwargs["next_run_time"] = timezone.now()
        if constants.SCHEDULER_IS_KONTESTS_ACTIVE:
            refresh_kontests_kwargs["next_run_time"] = timezone.now()
            notify_nearest_contests_kwargs["next_run_time"] = timezone.now()

    # Remove stale kontests jobs and their executions before adding new ones
    if not constants.SCHEDULER_IS_KONTESTS_ACTIVE:
        for job_id in ["refresh_kontests", "notify_nearest_contests"]:
            _remove_job_safe(scheduler, job_id)

    # Add tasks to Scheduler
    scheduler.add_job(**refresh_users_from_leetcode_kwargs)
    scheduler.add_job(**update_users_cached_solved_stats_kwargs)
    scheduler.add_job(**create_daily_statistics_kwargs)
    if constants.SCHEDULER_IS_KONTESTS_ACTIVE:
        scheduler.add_job(**refresh_kontests_kwargs)
        scheduler.add_job(**notify_nearest_contests_kwargs)

    # And finally start.
    scheduler.start()
