from datetime import timedelta
from typing import Any, Dict, Optional

from django.utils import timezone

from config import constants
from contest.models import ContestNotification


def get_closest_contest_notifications(
    nearest_x_minutes: Optional[int] = None,
    is_notified: Optional[bool] = None,
    channel_id: Optional[int] = None,
):
    if nearest_x_minutes is None:
        nearest_x_minutes = constants.NEAREST_X_MINUTES_TO_SHOW_CONTESTS

    now = timezone.now()
    closest = now + timedelta(minutes=nearest_x_minutes)

    kwargs: Dict[str, Any] = {
        "contest__start_time__gte": now,
        "contest__start_time__lte": closest,
    }

    if is_notified is not None:
        kwargs["is_notified"] = is_notified

    if channel_id is not None:
        kwargs["channel_id"] = channel_id

    return (
        ContestNotification.objects.filter(**kwargs)
        .select_related("contest", "subscription__channel")
        .order_by("contest__start_time")
    )
