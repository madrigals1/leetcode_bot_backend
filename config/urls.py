from django.contrib import admin
from django.urls import include, path

from config.router import channel_router
from config.router import router as default_router

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/auth/", include("rest_framework.urls")),
    path("api/v1/", include(default_router.urls)),
    path("api/v1/", include(channel_router.urls)),
]
