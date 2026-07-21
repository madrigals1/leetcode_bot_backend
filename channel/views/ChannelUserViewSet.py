from rest_framework import status
from rest_framework.response import Response

from channel.models import ChannelUser
from channel.serializers import ChannelUserReadOnlySerializer, ChannelUserSerializer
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

    def get_queryset(self):
        queryset = super().get_queryset()
        channel_pk = self.kwargs.get("channel_pk")
        if channel_pk:
            queryset = queryset.filter(channel_id=channel_pk)
        user_pk = self.kwargs.get("user_pk")
        if user_pk:
            queryset = queryset.filter(user_id=user_pk)
        return queryset

    def create(self, request, *args, **kwargs):
        channel_pk = self.kwargs.get("channel_pk")
        if channel_pk:
            request.data["channel"] = channel_pk
        user_pk = self.kwargs.get("user_pk")
        if user_pk:
            request.data["user"] = user_pk
        return super().create(request, *args, **kwargs)
