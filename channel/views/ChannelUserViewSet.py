from rest_framework.filters import OrderingFilter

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
    filter_backends = [OrderingFilter]
    ordering_fields = ["user__solved", "user__solved_cml", "user__username", "created_at"]
    ordering = ["-user__solved"]
    nested_fields = {
        "channel_pk": "channel_id",
        "user_pk": "user_id",
    }
