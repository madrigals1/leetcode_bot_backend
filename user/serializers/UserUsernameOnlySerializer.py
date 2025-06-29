from rest_framework import serializers

from user.validators import USERNAME_VALIDATOR


class UserUsernameOnlySerializer(serializers.Serializer):
    username = serializers.CharField(
        max_length=30,
        required=True,
        validators=[USERNAME_VALIDATOR],
    )
