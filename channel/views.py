from channel.models import Channel, ChannelUser
from channel.serializers import (
    ChannelSerializer,
    ChannelUserReadOnlySerializer,
    ChannelUserSerializer,
)
from meta.views import CustomModelViewSet


class ChannelViewSet(CustomModelViewSet):
    queryset = Channel.objects.all()
    serializer_class = ChannelSerializer


class ChannelUserViewSet(CustomModelViewSet):
    queryset = ChannelUser.objects.all()
    serializer_class = ChannelUserSerializer
    serializer_classes = {
        "list": ChannelUserReadOnlySerializer,
        "retrieve": ChannelUserReadOnlySerializer,
    }
