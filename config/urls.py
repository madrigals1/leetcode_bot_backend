from django.conf import settings
from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView

from config import constants
from config.health_check import health_check
from config.router import (
    channel_subscriptions_router,
    channel_users_router,
    contest_notifications_router,
)
from config.router import router as default_router
from config.router import (
    subscription_notifications_router,
    user_channels_router,
)
from scheduler import scheduler
from user.views import (
    ThrottledTokenObtainPairView,
    ThrottledTokenRefreshView,
    ThrottledTokenVerifyView,
)
from utils.misc import only_truthy

urlpatterns = only_truthy(
    [
        # Health check
        path("health/", health_check, name="health_check"),
        # Root redirect to API
        path("", RedirectView.as_view(url="/api/v1/", permanent=False)),
        # Admin
        path("admin/", admin.site.urls),
        # API
        path("api/auth/", include("rest_framework.urls")),
        path("api/health/", health_check, name="api_health_check"),
        # JWT Authentication
        path(
            "api/token/",
            ThrottledTokenObtainPairView.as_view(),
            name="token_obtain_pair",
        ),
        path(
            "api/token/refresh/",
            ThrottledTokenRefreshView.as_view(),
            name="token_refresh",
        ),
        path(
            "api/token/verify/",
            ThrottledTokenVerifyView.as_view(),
            name="token_verify",
        ),
        # API endpoints
        path("api/v1/", include(default_router.urls)),
        path("api/v1/", include(channel_users_router.urls)),
        path("api/v1/", include(channel_subscriptions_router.urls)),
        path("api/v1/", include(contest_notifications_router.urls)),
        path("api/v1/", include(subscription_notifications_router.urls)),
        path("api/v1/", include(user_channels_router.urls)),
        # Debugging
        (
            path("__debug__/", include("debug_toolbar.urls"))
            if constants.ENABLE_DJANGO_DEBUG_TOOLBAR
            else ""
        ),
    ]
)

if settings.SCHEDULER_IS_ACTIVE:
    scheduler.start_jobs()
