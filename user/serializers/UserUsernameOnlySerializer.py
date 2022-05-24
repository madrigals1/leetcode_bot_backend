from rest_framework import serializers


class UserUsernameOnlySerializer(serializers.Serializer):
    id = serializers.IntegerField(required=False)
    username = serializers.CharField()
