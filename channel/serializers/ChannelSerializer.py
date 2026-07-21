from rest_framework import serializers

from channel.models import Channel


class ChannelSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)
    url = serializers.HyperlinkedIdentityField(
        view_name="channel-detail",
        lookup_field="chat_id",
    )
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)

    class Meta:
        model = Channel
        fields = [
            "id",
            "url",
            "chat_id",
            "created_at",
            "updated_at",
        ]
