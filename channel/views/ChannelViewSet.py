from django.db import IntegrityError
from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response

from channel.models import Channel
from channel.serializers import (
    ChannelChatIdSerializer,
    ChannelGetOrCreateResponseSerializer,
    ChannelSerializer,
)
from channel.serializers.ChannelReadOnlySerializer import ChannelReadOnlySerializer
from daily_stats.services import update_cached_solved_stats
from leetcode.graphql.exceptions import LeetcodeUserDoesNotExist
from leetcode.services import refresh_user
from meta.errors import ErrorCode, ErrorResponse
from meta.views import CustomModelViewSet
from subscription.models.Subscription import Subscription
from subscription.serializers import SubscriptionTypeSerializer
from subscription.serializers.SubscriptionSerializer import SubscriptionSerializer


class ChannelViewSet(CustomModelViewSet):
    queryset = Channel.objects.prefetch_related("subscriptions")
    serializer_class = ChannelSerializer
    serializer_classes = {
        "list": ChannelReadOnlySerializer,
        "retrieve": ChannelReadOnlySerializer,
    }
    filterset_fields = ["chat_id"]
    lookup_field = "chat_id"

    @action(
        methods=["post"],
        detail=False,
        url_path="get-or-create",
        serializer_class=ChannelChatIdSerializer,
    )
    def get_or_create(self, request):
        """Get existing channel or create new one by chat_id"""
        serializer = ChannelChatIdSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        chat_id = serializer.validated_data["chat_id"]
        channel, created = Channel.objects.get_or_create(chat_id=chat_id)

        response_data = {
            "channel": channel,
            "created": created,
            "message": "Channel created successfully" if created else "Channel found",
        }

        response_serializer = ChannelGetOrCreateResponseSerializer(
            response_data, context={"request": request}
        )

        return Response(
            response_serializer.data,
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )

    @action(
        methods=["get"],
        detail=True,
        url_path="refresh",
        serializer_class=None,
    )
    def refresh(self, request, **kwargs):
        chat_id = self.kwargs.get("chat_id")
        channel = Channel.objects.prefetch_related("channel_users__user").get(
            chat_id=chat_id
        )

        channel_users = list(channel.channel_users.all())
        for index, channel_user in enumerate(channel_users):
            try:
                refresh_user(channel_user.user, index, update_cached_stats=False)
            except LeetcodeUserDoesNotExist:
                continue

        update_cached_solved_stats(
            user_ids=[channel_user.user_id for channel_user in channel_users]
        )

        return Response(
            data={"detail": "Channel is refreshed"}, status=status.HTTP_200_OK
        )

    @action(
        methods=["post"],
        detail=True,
        url_path="subscribe",
        serializer_class=SubscriptionTypeSerializer,
    )
    def subscribe(self, request, **kwargs):
        serializer = SubscriptionTypeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            channel = Channel.objects.get(chat_id=self.kwargs.get("chat_id"))
            subscription = Subscription.objects.create(
                channel_id=channel.id, type=serializer.data["type"]
            )
            serializer = SubscriptionSerializer(
                subscription, context={"request": request}
            )

            return Response(data=serializer.data, status=status.HTTP_200_OK)
        except IntegrityError:
            return ErrorResponse(
                ErrorCode.SUBSCRIPTION_ALREADY_EXISTS,
                http_status=status.HTTP_400_BAD_REQUEST,
            )

    @action(
        methods=["post"],
        detail=True,
        url_path="unsubscribe",
        serializer_class=SubscriptionTypeSerializer,
    )
    def unsubscribe(self, request, **kwargs):
        serializer = SubscriptionTypeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            channel = Channel.objects.get(chat_id=self.kwargs.get("chat_id"))
            subscription = Subscription.objects.get(
                channel_id=channel.id, type=serializer.data["type"]
            )
            subscription.delete()

            return Response(data={"detail": "Unsubscribed"}, status=status.HTTP_200_OK)
        except Subscription.DoesNotExist:
            return ErrorResponse(
                ErrorCode.SUBSCRIPTION_NOT_FOUND,
                http_status=status.HTTP_404_NOT_FOUND,
            )
