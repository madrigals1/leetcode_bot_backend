from rest_framework import serializers


class UserCountRequestSerializer(serializers.Serializer):
    channel_id = serializers.IntegerField(required=False)
