from rest_framework import serializers

from user.models import User


class UserRatingSerializer(serializers.ModelSerializer):
    """Serializer with limited fields for filtered/optimized views"""

    placement = serializers.IntegerField(read_only=True)

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "solved",
            "solved_cml",
            "placement",
        ]
        read_only_fields = [
            "id",
            "solved",
            "placement",
            "solved_cml",
        ]
