from contest.models import ContestNotification
from contest.serializers import (
    ContestNotificationReadOnlySerializer,
    ContestNotificationSerializer,
)
from meta.views import CustomModelViewSet


class ContestNotificationViewSet(CustomModelViewSet):
    queryset = ContestNotification.objects.select_related("contest", "subscription")
    serializer_class = ContestNotificationSerializer
    serializer_classes = {
        "list": ContestNotificationReadOnlySerializer,
        "retrieve": ContestNotificationReadOnlySerializer,
    }
