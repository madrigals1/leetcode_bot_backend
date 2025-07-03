from django.conf import settings
from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView
from rest_framework_simplejwt.views import TokenRefreshView, TokenVerifyView

from config import constants
from config.router import router as default_router
from scheduler import scheduler
from user.views.AuthViewSet import CustomTokenObtainPairView
from utils.misc import only_truthy

urlpatterns = only_truthy(
    [
        # Root redirect to API
        path("", RedirectView.as_view(url="/api/v1/", permanent=False)),
        # Admin
        path("admin/", admin.site.urls),
        # API
        path("api/auth/", include("rest_framework.urls")),
        # JWT Authentication
        path(
            "api/token/", CustomTokenObtainPairView.as_view(), name="token_obtain_pair"
        ),
        path("api/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
        path("api/token/verify/", TokenVerifyView.as_view(), name="token_verify"),
        # API endpoints
        path("api/v1/", include(default_router.urls)),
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
