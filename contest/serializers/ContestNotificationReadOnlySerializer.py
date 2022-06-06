from subscription.serializers import SubscriptionSerializer

from .ContestNotificationSerializer import ContestNotificationSerializer
from .ContestSerializer import ContestSerializer


class ContestNotificationReadOnlySerializer(ContestNotificationSerializer):
    subscription = SubscriptionSerializer()
    contest = ContestSerializer()
