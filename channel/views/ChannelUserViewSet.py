from rest_framework.filters import OrderingFilter

from channel.models import ChannelUser
from channel.serializers import (
    ChannelUserNestedReadOnlySerializer,
    ChannelUserReadOnlySerializer,
    ChannelUserSerializer,
)
from meta.views import CustomModelViewSet


class ChannelUserViewSet(CustomModelViewSet):
    queryset = (
        ChannelUser.objects.select_related("channel", "user")
        .prefetch_related("channel__subscriptions")
        .order_by("-user__solved")
    )
    serializer_class = ChannelUserSerializer
    serializer_classes = {
        "list": ChannelUserReadOnlySerializer,
        "retrieve": ChannelUserReadOnlySerializer,
    }
    filter_backends = [OrderingFilter]
    ordering_fields = [
        "user__solved",
        "user__solved_cml",
        "user__username",
        "created_at",
    ]
    ordering = ["-user__solved"]

    def get_serializer_class(self):
        if self.kwargs.get("channel_chat_id"):
            return ChannelUserNestedReadOnlySerializer
        return super().get_serializer_class()

    def get_queryset(self):
        queryset = super().get_queryset()
        channel_chat_id = self.kwargs.get("channel_chat_id")
        if channel_chat_id:
            queryset = queryset.filter(channel__chat_id=channel_chat_id)
        user_pk = self.kwargs.get("user_pk")
        if user_pk:
            queryset = queryset.filter(user_id=user_pk)
        return queryset

    def create(self, request, *args, **kwargs):
        channel_chat_id = self.kwargs.get("channel_chat_id")
        if channel_chat_id:
            from channel.models import Channel

            channel = Channel.objects.filter(chat_id=channel_chat_id).first()
            if channel:
                request.data["channel"] = channel.id
        user_pk = self.kwargs.get("user_pk")
        if user_pk:
            request.data["user"] = user_pk
        return super().create(request, *args, **kwargs)
