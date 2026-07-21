from user.serializers import UserSerializer

from .ChannelUserSerializer import ChannelUserSerializer


class ChannelUserNestedReadOnlySerializer(ChannelUserSerializer):
    user = UserSerializer()

    class Meta:
        model = ChannelUserSerializer.Meta.model
        fields = [f for f in ChannelUserSerializer.Meta.fields if f != "channel"]
