from rest_framework import serializers

from user.models import TelegramUserClaim


class ClaimSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)
    url = serializers.HyperlinkedIdentityField(
        view_name="claim-detail",
    )
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)

    class Meta:
        model = TelegramUserClaim
        fields = [
            "id",
            "url",
            "telegram_username",
            "leetcode_username",
            "chat_id",
            "created_at",
            "updated_at",
        ]
