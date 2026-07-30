from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import OrderingFilter

from meta.views import CustomModelViewSet
from user.models import TelegramUserClaim
from user.serializers.ClaimSerializer import ClaimSerializer


class ClaimViewSet(CustomModelViewSet):
    queryset = TelegramUserClaim.objects.all()
    serializer_class = ClaimSerializer
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_fields = ["telegram_username", "leetcode_username", "chat_id"]
    ordering_fields = ["created_at", "updated_at", "telegram_username"]
    ordering = ["-updated_at"]
