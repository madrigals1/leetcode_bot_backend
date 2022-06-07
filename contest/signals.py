from datetime import datetime

import pytz
from django.db.models.signals import post_save
from django.dispatch import receiver

from contest.models import Contest, ContestNotification
from subscription import types as subscription_types
from subscription.models import Subscription


@receiver(post_save, sender=Contest)
def post_save_contest(sender, instance, created, **kwargs):
    if instance.start_time >= datetime.now(tz=pytz.UTC):
        for subscription in Subscription.objects.filter(
            type=subscription_types.SUBSCRIPTION__TYPE__CONTEST
        ).only("id"):
            ContestNotification.objects.get_or_create(
                contest_id=instance.id, subscription_id=subscription.id
            )
