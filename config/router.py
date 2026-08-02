from rest_framework import routers
from rest_framework_nested.routers import NestedSimpleRouter

from admin.views import AdminViewSet
from channel import views as channel_views
from config.health_check import HealthCheckViewSet
from contest import views as contest_views
from subscription import views as subscription_views
from user import views as user_views

router = routers.DefaultRouter()


# --------------------------------------------------------------------------------------
# health checks
# --------------------------------------------------------------------------------------

router.register(r"health", HealthCheckViewSet, basename="health")

# --------------------------------------------------------------------------------------
# admin
# --------------------------------------------------------------------------------------

router.register(r"admin", AdminViewSet, basename="admin")

# --------------------------------------------------------------------------------------
# authentication
# --------------------------------------------------------------------------------------

router.register(r"auth", user_views.AuthViewSet, basename="auth")

# --------------------------------------------------------------------------------------
# user
# --------------------------------------------------------------------------------------

router.register(r"users", user_views.UserViewSet, basename="user")

user_channels_router = NestedSimpleRouter(router, r"users", lookup="user")
user_channels_router.register(
    r"channels",
    channel_views.ChannelUserViewSet,
    basename="user-channels",
)

# --------------------------------------------------------------------------------------
# tracks
# --------------------------------------------------------------------------------------

router.register(r"tracks", user_views.TrackViewSet, basename="track")

# --------------------------------------------------------------------------------------
# subscription
# --------------------------------------------------------------------------------------

router.register(
    r"subscriptions", subscription_views.SubscriptionViewSet, basename="subscription"
)

subscription_notifications_router = NestedSimpleRouter(
    router, r"subscriptions", lookup="subscription"
)
subscription_notifications_router.register(
    r"notifications",
    contest_views.ContestNotificationViewSet,
    basename="subscription-notifications",
)

# --------------------------------------------------------------------------------------
# channel
# --------------------------------------------------------------------------------------

router.register(r"channels", channel_views.ChannelViewSet, basename="channel")
router.register(
    r"channel-users", channel_views.ChannelUserViewSet, basename="channeluser"
)

channel_users_router = NestedSimpleRouter(router, r"channels", lookup="channel")
channel_users_router.register(
    r"users", channel_views.ChannelUserViewSet, basename="channel-users"
)

channel_subscriptions_router = NestedSimpleRouter(router, r"channels", lookup="channel")
channel_subscriptions_router.register(
    r"subscriptions",
    subscription_views.SubscriptionViewSet,
    basename="channel-subscriptions",
)

# --------------------------------------------------------------------------------------
# contest
# --------------------------------------------------------------------------------------

router.register(r"contests", contest_views.ContestViewSet, basename="contest")
router.register(
    r"contest-notifications",
    contest_views.ContestNotificationViewSet,
    basename="contestnotification",
)

contest_notifications_router = NestedSimpleRouter(router, r"contests", lookup="contest")
contest_notifications_router.register(
    r"notifications",
    contest_views.ContestNotificationViewSet,
    basename="contest-notifications",
)
