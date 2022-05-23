from typing import Any

from channel.models import Channel, ChannelUser
from channel.serializers import (
    ChannelSerializer,
    ChannelUserReadOnlySerializer,
    ChannelUserSerializer,
)
from meta.mixins import NestedRedirectAction
from meta.views import CustomModelViewSet

ChannelViewSetNR: Any = NestedRedirectAction("channel-users")


class ChannelViewSet(ChannelViewSetNR, CustomModelViewSet):
    # /api/v1/channels/
    queryset = Channel.objects.all()
    serializer_class = ChannelSerializer


class ChannelUserViewSet(CustomModelViewSet):
    # /api/v1/channel-users/
    queryset = ChannelUser.objects.select_related("channel", "user")
    serializer_class = ChannelUserSerializer
    serializer_classes = {
        "list": ChannelUserReadOnlySerializer,
        "retrieve": ChannelUserReadOnlySerializer,
    }
    nested_routes = {
        # /api/v1/channels/{id}/channel-users/
        "channel_pk": {"channel_id": "kw"},
    }
