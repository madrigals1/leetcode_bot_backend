from rest_framework import serializers


class ChannelUserCreateResponseSerializer(serializers.Serializer):
    """Serializer for add_to_channel response"""

    message = serializers.CharField(read_only=True)
    channel_user_id = serializers.IntegerField(read_only=True)
    user_id = serializers.IntegerField(read_only=True)
    channel_id = serializers.IntegerField(read_only=True)
    relationship_created = serializers.BooleanField(read_only=True)
    user_created = serializers.BooleanField(read_only=True)
    channel_created = serializers.BooleanField(read_only=True)
