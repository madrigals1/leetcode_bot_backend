from meta.views import CustomModelViewSet
from user.models import User
from user.serializers import UserSerializer


class UserViewSet(CustomModelViewSet):
    # /api/v1/users/
    queryset = User.objects.all()
    serializer_class = UserSerializer
