from typing import Any

from channel.models import Channel
from channel.serializers import ChannelSerializer
from meta.mixins import NestedRedirectAction
from meta.views import CustomModelViewSet

ChannelViewSetNR: Any = NestedRedirectAction("channel-users")


class ChannelViewSet(ChannelViewSetNR, CustomModelViewSet):
    queryset = Channel.objects.all()
    serializer_class = ChannelSerializer
