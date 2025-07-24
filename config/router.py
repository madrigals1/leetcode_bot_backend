from rest_framework import routers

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
# authentication
# --------------------------------------------------------------------------------------

router.register(r"auth", user_views.AuthViewSet, basename="auth")

# --------------------------------------------------------------------------------------
# user
# --------------------------------------------------------------------------------------

router.register(r"users", user_views.UserViewSet, basename="user")

# --------------------------------------------------------------------------------------
# subscription
# --------------------------------------------------------------------------------------

router.register(
    r"subscriptions", subscription_views.SubscriptionViewSet, basename="subscription"
)

# --------------------------------------------------------------------------------------
# channel
# --------------------------------------------------------------------------------------

router.register(r"channels", channel_views.ChannelViewSet, basename="channel")
router.register(
    r"channel-users", channel_views.ChannelUserViewSet, basename="channeluser"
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
