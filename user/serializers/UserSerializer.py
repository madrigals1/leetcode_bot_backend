from rest_framework import serializers

from user.models import User


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            "id",
            "url",
            "username",
            "solved",
            "solved_cml",
            "data",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "url",
            "solved",
            "solved_cml",
            "data",
            "created_at",
            "updated_at",
        ]
