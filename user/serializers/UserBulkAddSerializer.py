from rest_framework import serializers


class UserBulkAddSerializer(serializers.Serializer):
    usernames = serializers.ListField(child=serializers.CharField(), default=[])
