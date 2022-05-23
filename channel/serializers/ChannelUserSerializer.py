from rest_framework import serializers

from channel.models import ChannelUser


class ChannelUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChannelUser
        fields = ["id", "url", "channel", "user", "created_at", "updated_at"]
