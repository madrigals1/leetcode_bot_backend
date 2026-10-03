from rest_framework import serializers


class ChannelUserRemoveResponseSerializer(serializers.Serializer):
    """Serializer for remove-from-channel response"""

    message = serializers.CharField(read_only=True)
    user_id = serializers.IntegerField(read_only=True)
    channel_id = serializers.IntegerField(read_only=True)
    relationship_removed = serializers.BooleanField(read_only=True)
    tracks_removed = serializers.IntegerField(read_only=True)
