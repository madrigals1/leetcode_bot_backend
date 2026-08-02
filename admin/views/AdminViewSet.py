from django_apscheduler.models import DjangoJob, DjangoJobExecution
from rest_framework import status
from rest_framework.decorators import action
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response
from rest_framework.reverse import reverse
from rest_framework.viewsets import ViewSet

from admin.serializers import AdminDataSerializer
from channel.models import Channel, ChannelUser
from contest.models import Contest, ContestNotification
from meta.errors import ErrorCode, ErrorResponse
from subscription.models import Subscription
from user.models import User, UserTrack


class AdminViewSet(ViewSet):
    """
    Admin endpoints for the LeetCode bot backend.
    """

    permission_classes = [IsAdminUser]

    def list(self, request):
        return Response(
            {
                "data": reverse("admin-data", request=request),
            },
            status=status.HTTP_200_OK,
        )

    @action(detail=False, methods=["get"], url_path="data")
    def data(self, request):
        try:
            oldest_user = User.objects.order_by("updated_at").first()

            scheduled_jobs = []
            for django_job in DjangoJob.objects.all():
                last_execution = (
                    DjangoJobExecution.objects.filter(job_id=django_job.id)
                    .order_by("-run_time")
                    .first()
                )
                scheduled_jobs.append(
                    {
                        "id": django_job.id,
                        "last_run_at": (
                            last_execution.run_time if last_execution else None
                        ),
                        "last_duration": (
                            last_execution.duration if last_execution else None
                        ),
                        "last_status": (
                            last_execution.status if last_execution else None
                        ),
                        "next_run_at": django_job.next_run_time,
                    }
                )

            data = AdminDataSerializer(
                data={
                    "total_users": User.objects.count(),
                    "total_channels": Channel.objects.count(),
                    "total_channel_users": ChannelUser.objects.count(),
                    "total_tracks": UserTrack.objects.count(),
                    "total_subscriptions": Subscription.objects.count(),
                    "total_contests": Contest.objects.count(),
                    "total_contest_notifications": ContestNotification.objects.count(),
                    "oldest_updated_user": (
                        oldest_user.username if oldest_user else None
                    ),
                    "oldest_updated_at": (
                        oldest_user.updated_at if oldest_user else None
                    ),
                    "scheduled_jobs": scheduled_jobs,
                }
            )
            data.is_valid(raise_exception=True)
            return Response(data.data, status=status.HTTP_200_OK)
        except Exception as e:
            return ErrorResponse(
                ErrorCode.DATA_NOT_FOUND,
                reason=f"Failed to fetch admin data: {str(e)}",
                http_status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )
