from rest_framework import serializers

from .ChannelSerializer import ChannelSerializer


class ChannelGetOrCreateResponseSerializer(serializers.Serializer):
    """Serializer for get-or-create response"""

    channel = ChannelSerializer(read_only=True)
    created = serializers.BooleanField(read_only=True)
    message = serializers.CharField(read_only=True)
