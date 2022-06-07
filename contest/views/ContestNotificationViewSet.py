from datetime import datetime, timedelta

import pytz
from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response

from config import constants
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

    @action(methods=["get"], detail=False, url_path="closest")
    def closest(self, request, pk=None):
        now = datetime.now(tz=pytz.UTC)
        closest = now + timedelta(minutes=constants.LAST_X_MINUTES_TO_SHOW_CONTESTS)

        contest_notifications = (
            ContestNotification.objects.filter(
                contest__start_time__gte=now,
                contest__start_time__lte=closest,
                is_notified=False,
            )
            .select_related("contest", "subscription")
            .order_by("contest__start_time")
        )
        serializer = ContestNotificationReadOnlySerializer(
            contest_notifications, many=True, context={"request": request}
        )

        return Response(data=serializer.data, status=status.HTTP_200_OK)
