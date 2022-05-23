from user.serializers import UserSerializer

from .ChannelSerializer import ChannelSerializer
from .ChannelUserSerializer import ChannelUserSerializer


class ChannelUserReadOnlySerializer(ChannelUserSerializer):
    channel = ChannelSerializer()
    user = UserSerializer()
