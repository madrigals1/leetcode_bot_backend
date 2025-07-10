import time

from django.db import connection
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods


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
    except Exception as e:
        db_status = f"unhealthy: {str(e)}"

    # Determine overall health status
    is_healthy = db_status == "healthy"

    response_data = {
        "status": "healthy" if is_healthy else "unhealthy",
        "timestamp": time.time(),
        "database": db_status,
        "service": "leetcode_bot_backend",
        "version": "1.0.0",
    }

    status_code = 200 if is_healthy else 503

    return JsonResponse(response_data, status=status_code)
