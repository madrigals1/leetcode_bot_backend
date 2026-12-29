import logging
from datetime import date, timedelta
from typing import Iterable, Optional, Tuple

from django.db.models import OuterRef, Subquery
from django.utils import timezone

from daily_stats.models import DailyStat

logger = logging.getLogger(__name__)

SOLVED_WINDOW_FIELDS: Tuple[Tuple[str, int], ...] = (
    ("solved_last_day", 1),
    ("solved_last_7_days", 7),
    ("solved_last_14_days", 14),
    ("solved_last_30_days", 30),
    ("solved_last_90_days", 90),
    ("solved_last_365_days", 365),
)

SOLVED_WINDOW_FIELD_NAMES = [field for field, _ in SOLVED_WINDOW_FIELDS]


def _earliest_solved_subquery(from_date: date, to_date: date) -> Subquery:
    return Subquery(
        DailyStat.objects.filter(
            user_id=OuterRef("pk"),
            date__gte=from_date,
            date__lte=to_date,
        )
        .order_by("date")
        .values("solved")[:1]
    )


def update_cached_solved_stats(user_ids: Optional[Iterable[int]] = None) -> int:
    """Recompute cached rolling-window solved counts on User in 1 SELECT + 0/1 bulk UPDATE.

    Uses the (user_id, date) unique index on daily_stats so each window performs a
    single O(log N) index lookup, skips loading the User.data JSON blob via .only(),
    and only updates rows whose cached values actually changed (preserving updated_at).
    """
    from user.models import User

    queryset = User.objects.all()
    if user_ids is not None:
        id_list = list(user_ids)
        if not id_list:
            return 0
        queryset = queryset.filter(pk__in=id_list)

    today = timezone.localdate()
    annotations = {
        f"_baseline_{days}": _earliest_solved_subquery(
            today - timedelta(days=days), today
        )
        for _, days in SOLVED_WINDOW_FIELDS
    }

    users = list(
        queryset.only("id", "solved", *SOLVED_WINDOW_FIELD_NAMES).annotate(
            **annotations
        )
    )

    to_update = []
    for user in users:
        changed = False
        for field_name, days in SOLVED_WINDOW_FIELDS:
            baseline = getattr(user, f"_baseline_{days}")
            new_value = 0 if baseline is None else max(0, user.solved - baseline)
            if getattr(user, field_name) != new_value:
                setattr(user, field_name, new_value)
                changed = True
        if changed:
            to_update.append(user)

    if to_update:
        User.objects.bulk_update(to_update, SOLVED_WINDOW_FIELD_NAMES, batch_size=500)

    logger.info(
        "Updated cached solved stats for %d/%d user(s)",
        len(to_update),
        len(users),
    )
    return len(to_update)
