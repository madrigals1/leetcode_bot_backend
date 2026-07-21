import logging
from functools import wraps

from django.utils import timezone

logger = logging.getLogger(__name__)


def timelogger(name="action"):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            ts = timezone.now()
            logger.info("%s started at %s", name, ts)

            result = func(*args, **kwargs)

            te = timezone.now()
            time_elapsed = (te - ts).total_seconds()

            logger.info("%s took %s seconds", name, round(time_elapsed, 2))

            return result

        return wrapper

    return decorator
