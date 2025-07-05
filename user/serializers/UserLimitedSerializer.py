from rest_framework import serializers

from user.models import User


class UserLimitedSerializer(serializers.ModelSerializer):
    """Serializer with limited fields for filtered/optimized views"""

    class Meta:
        model = User
        fields = [
            "id",
            "url",
            "username",
            "solved",
        ]
        read_only_fields = [
            "id",
            "url",
            "solved",
        ]
