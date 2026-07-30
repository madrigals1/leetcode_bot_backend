from typing import Any, Dict

from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response

from channel.models import Channel
from meta.errors import ErrorCode, ErrorResponse
from meta.views import CustomModelViewSet
from subscription.models import Subscription
from subscription.serializers import (
    SubscriptionReadOnlySerializer,
    SubscriptionSerializer,
    SubscriptionTypeAndChannelSerializer,
)


class SubscriptionViewSet(CustomModelViewSet):
    queryset = Subscription.objects.select_related("channel")
    serializer_class = SubscriptionSerializer
    serializer_classes: Dict[str, Any] = {
        "list": SubscriptionReadOnlySerializer,
        "retrieve": SubscriptionReadOnlySerializer,
    }

    def get_queryset(self):
        queryset = super().get_queryset()
        channel_chat_id = self.kwargs.get("channel_chat_id")
        if channel_chat_id:
            queryset = queryset.filter(channel__chat_id=channel_chat_id)
        return queryset

    def create(self, request, *args, **kwargs):
        channel_chat_id = self.kwargs.get("channel_chat_id")
        if channel_chat_id:
            channel = Channel.objects.filter(chat_id=channel_chat_id).first()
            if channel:
                request.data["channel"] = channel.id
        return super().create(request, *args, **kwargs)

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
            return ErrorResponse(
                ErrorCode.SUBSCRIPTION_NOT_FOUND,
                http_status=status.HTTP_404_NOT_FOUND,
            )
