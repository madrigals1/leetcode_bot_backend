from datetime import date, timedelta
from typing import Tuple

from django.db.models import OuterRef, Subquery
from django.utils import timezone

from daily_stats import types as daily_stats_types
from daily_stats.models import DailyStat


def get_last_90_days_window() -> Tuple[date, date]:
    to_date = timezone.localdate()
    days = daily_stats_types.PERIOD__DAYS[daily_stats_types.PERIOD__THREE_MONTHS]
    from_date = to_date - timedelta(days=days - 1)
    return from_date, to_date


def earliest_90d_solved_subquery(user_ref: str = "pk") -> Subquery:
    from_date, to_date = get_last_90_days_window()
    return Subquery(
        DailyStat.objects.filter(
            user_id=OuterRef(user_ref),
            date__gte=from_date,
            date__lte=to_date,
        )
        .order_by("date")
        .values("solved")[:1]
    )


def get_solved_last_90_days(user) -> int:
    from user.models import User

    if not isinstance(user, User):
        return 0

    if hasattr(user, "earliest_90d_solved"):
        earliest = user.earliest_90d_solved
    else:
        from_date, to_date = get_last_90_days_window()
        earliest = (
            DailyStat.objects.filter(
                user=user,
                date__gte=from_date,
                date__lte=to_date,
            )
            .order_by("date")
            .values_list("solved", flat=True)
            .first()
        )

    if earliest is None:
        return 0

    return max(0, user.solved - earliest)
