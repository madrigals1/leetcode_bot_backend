import logging
import time

from django.db import connection
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from rest_framework import status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.viewsets import ViewSet

logger = logging.getLogger(__name__)

# Track when the application started for uptime calculation
_START_TIME = time.monotonic()


def _get_uptime() -> float:
    """Return uptime in seconds since application started."""
    return time.monotonic() - _START_TIME


@csrf_exempt
@require_http_methods(["GET"])
def health_check(request):
    """
    Health check endpoint that verifies:
    1. The API is running
    2. Database connectivity
    3. Returns basic system info
    """
    try:
        # Check database connectivity
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            db_status = "healthy"
    except Exception:
        logger.exception("Health check database connectivity failed")
        db_status = "unhealthy"

    # Determine overall health status
    is_healthy = db_status == "healthy"

    response_data = {
        "status": "healthy" if is_healthy else "unhealthy",
        "timestamp": time.time(),
        "uptime": _get_uptime(),
        "database": db_status,
        "service": "leetcode_bot_backend",
        "version": "1.0.0",
    }

    status_code = 200 if is_healthy else 503

    return JsonResponse(response_data, status=status_code)


class HealthCheckViewSet(ViewSet):
    """
    ViewSet for health check endpoints
    """

    @action(
        detail=False,
        methods=["get"],
        permission_classes=[IsAuthenticated],
        url_path="auth",
        url_name="health_auth",
    )
    def authenticated_health_check(self, request):
        """
        Authenticated health check endpoint that verifies:
        1. The API is running
        2. Database connectivity
        3. User authentication status
        4. Returns user-specific information
        """
        try:
            # Check database connectivity
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                db_status = "healthy"
        except Exception:
            logger.exception("Authenticated health check database connectivity failed")
            db_status = "unhealthy"

        # Get user information
        user = request.user
        user_data = {
            "id": user.id,
            "username": user.username,
            "is_authenticated": user.is_authenticated,
            "is_active": user.is_active,
            "date_joined": user.date_joined.isoformat() if user.date_joined else None,
            "last_login": user.last_login.isoformat() if user.last_login else None,
        }

        # Add LeetCode-specific user data if available
        if hasattr(user, "solved"):
            user_data.update(
                {
                    "solved": user.solved,
                    "solved_cml": user.solved_cml,
                }
            )

        # Determine overall health status
        is_healthy = db_status == "healthy" and user.is_authenticated

        response_data = {
            "status": "healthy" if is_healthy else "unhealthy",
            "timestamp": time.time(),
            "uptime": _get_uptime(),
            "database": db_status,
            "service": "leetcode_bot_backend",
            "version": "1.0.0",
            "authentication": (
                "authenticated" if user.is_authenticated else "unauthenticated"
            ),
            "user": user_data,
        }

        status_code = (
            status.HTTP_200_OK if is_healthy else status.HTTP_503_SERVICE_UNAVAILABLE
        )

        return Response(response_data, status=status_code)
