from user.serializers.UserSimplifiedSerializer import UserSimplifiedSerializer

from .ChannelUserSerializer import ChannelUserSerializer


class ChannelUserSimplifiedSerializer(ChannelUserSerializer):
    user = UserSimplifiedSerializer()

    class Meta:
        model = ChannelUserSerializer.Meta.model
        fields = [f for f in ChannelUserSerializer.Meta.fields if f != "channel"]
