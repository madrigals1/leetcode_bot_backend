from meta.views import CustomModelViewSet
from user.models import User
from user.serializers import UserSerializer


class UserViewSet(CustomModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
