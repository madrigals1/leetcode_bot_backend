from typing import Any, Dict

from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response

from meta.views import CustomModelViewSet
from subscription.models import Subscription
from subscription.serializers import (
    SubscriptionReadOnlySerializer,
    SubscriptionSerializer,
    SubscriptionTypeAndChannelSerializer,
)
from subscription.serializers.SubscriptionTypeSerializer import (
    SubscriptionTypeSerializer,
)


class SubscriptionViewSet(CustomModelViewSet):
    queryset = Subscription.objects.select_related("channel")
    serializer_class = SubscriptionSerializer
    serializer_classes: Dict[str, Any] = {
        "list": SubscriptionReadOnlySerializer,
        "retrieve": SubscriptionReadOnlySerializer,
    }

    @action(
        methods=["post"],
        detail=False,
        url_path="delete",
        serializer_class=SubscriptionTypeAndChannelSerializer,
    )
    def delete(self, request, pk=None):
        serializer = SubscriptionTypeAndChannelSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        channel_id = serializer.data["channel"]
        type = serializer.data["type"]

        try:
            subscription = Subscription.objects.get(channel_id=channel_id, type=type)
            subscription.delete()
            return Response(data={"detail": "success"}, status=status.HTTP_200_OK)
        except Subscription.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)
