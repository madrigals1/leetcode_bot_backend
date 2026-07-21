from channel.models import ChannelUser
from channel.serializers import ChannelUserReadOnlySerializer, ChannelUserSerializer
from meta.views import CustomModelViewSet


class ChannelUserViewSet(CustomModelViewSet):
    queryset = (
        ChannelUser.objects.select_related("channel", "user")
        .prefetch_related("channel__subscriptions")
        .order_by("-user__solved")
    )
    serializer_class = ChannelUserSerializer
    serializer_classes = {
        "list": ChannelUserReadOnlySerializer,
        "retrieve": ChannelUserReadOnlySerializer,
    }
    nested_fields = {
        "channel_pk": "channel_id",
        "user_pk": "user_id",
    }
