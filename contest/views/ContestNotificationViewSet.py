from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response

from contest.models import ContestNotification
from contest.serializers import (
    ContestNotificationReadOnlySerializer,
    ContestNotificationSerializer,
)
from contest.services import get_closest_contest_notifications
from meta.views import CustomModelViewSet


class ContestNotificationViewSet(CustomModelViewSet):
    queryset = ContestNotification.objects.select_related("contest", "subscription")
    serializer_class = ContestNotificationSerializer
    serializer_classes = {
        "list": ContestNotificationReadOnlySerializer,
        "retrieve": ContestNotificationReadOnlySerializer,
    }

    def get_queryset(self):
        queryset = super().get_queryset()
        contest_pk = self.kwargs.get("contest_pk")
        if contest_pk:
            queryset = queryset.filter(contest_id=contest_pk)
        subscription_pk = self.kwargs.get("subscription_pk")
        if subscription_pk:
            queryset = queryset.filter(subscription_id=subscription_pk)
        return queryset

    def create(self, request, *args, **kwargs):
        contest_pk = self.kwargs.get("contest_pk")
        if contest_pk:
            request.data["contest"] = contest_pk
        subscription_pk = self.kwargs.get("subscription_pk")
        if subscription_pk:
            request.data["subscription"] = subscription_pk
        return super().create(request, *args, **kwargs)

    @action(methods=["get"], detail=True, url_path="closest")
    def closest(self, request, pk=None):
        nearest_x_minutes = request.query_params.get("nearest_x_minutes", None)
        contest_notifications = get_closest_contest_notifications(
            nearest_x_minutes=nearest_x_minutes, channel_id=pk
        )
        serializer = ContestNotificationReadOnlySerializer(
            contest_notifications, many=True, context={"request": request}
        )

        return Response(data=serializer.data, status=status.HTTP_200_OK)
