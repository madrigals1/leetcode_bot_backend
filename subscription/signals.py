from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone

from contest.models import Contest, ContestNotification
from subscription import types
from subscription.models import Subscription


@receiver(post_save, sender=Subscription)
def post_save_subscription(sender, instance, created, **kwargs):
    if instance.type == types.SUBSCRIPTION__TYPE__CONTEST:
        for contest in Contest.objects.filter(start_time__gte=timezone.now()).only(
            "id"
        ):
            ContestNotification.objects.get_or_create(
                contest_id=contest.id, subscription_id=instance.id
            )
