from django.contrib import admin
from django.urls import include, path

from config import constants
from config.router import channel_router
from config.router import router as default_router
from utils.misc import only_truthy

urlpatterns = only_truthy(
    [
        # Admin
        path("admin/", admin.site.urls),
        # API
        path("api/auth/", include("rest_framework.urls")),
        path("api/v1/", include(default_router.urls)),
        path("api/v1/", include(channel_router.urls)),
        # Debugging
        path("__debug__/", include("debug_toolbar.urls"))
        if constants.ENABLE_DJANGO_DEBUG_TOOLBAR
        else "",
    ]
)
