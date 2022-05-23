from typing import Any, Dict

from meta.views import CustomModelViewSet
from subscription.models import Subscription
from subscription.serializers import (
    SubscriptionReadOnlySerializer,
    SubscriptionSerializer,
)


class SubscriptionViewSet(CustomModelViewSet):
    # /api/v1/subscriptions/
    queryset = Subscription.objects.select_related("channel")
    serializer_class = SubscriptionSerializer
    serializer_classes: Dict[str, Any] = {
        "list": SubscriptionReadOnlySerializer,
        "retrieve": SubscriptionReadOnlySerializer,
    }
