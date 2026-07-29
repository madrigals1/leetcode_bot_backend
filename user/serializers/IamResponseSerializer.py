from rest_framework import serializers


class IamResponseSerializer(serializers.Serializer):
    message = serializers.CharField()
    telegram_username = serializers.CharField()
    leetcode_username = serializers.CharField()
    chat_id = serializers.CharField()
    claim_created = serializers.BooleanField()
