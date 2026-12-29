import logging

from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet
from rest_framework_simplejwt.tokens import AccessToken, RefreshToken

from meta.errors import ErrorCode, ErrorResponse
from meta.throttling import AuthRateThrottle
from user.serializers.AuthSerializer import UserLoginSerializer
from user.serializers.UserSerializer import UserSerializer

logger = logging.getLogger(__name__)


class AuthViewSet(GenericViewSet):
    """ViewSet for authentication operations"""

    queryset = User.objects.all()

    def get_serializer_class(self):
        if self.action == "login":
            return UserLoginSerializer
        return UserSerializer

    @action(
        detail=False,
        methods=["post"],
        permission_classes=[AllowAny],
        throttle_classes=[AuthRateThrottle],
        url_path="login",
    )
    def login(self, request):
        """Login user with username and password"""
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            user = serializer.validated_data["user"]

            # Generate JWT tokens
            refresh = RefreshToken.for_user(user)
            access = AccessToken.for_user(user)

            # Add custom claims (username only, no email)
            refresh["username"] = user.username
            refresh["is_staff"] = user.is_staff
            access["username"] = user.username
            access["is_staff"] = user.is_staff

            return Response(
                {
                    "message": "Login successful",
                    "user": UserSerializer(user, context={"request": request}).data,
                    "tokens": {
                        "refresh": str(refresh),
                        "access": str(access),
                    },
                },
                status=status.HTTP_200_OK,
            )

        errors = serializer.errors
        non_field_errors = errors.get("non_field_errors", [])
        if non_field_errors:
            msg = str(non_field_errors[0])
            if msg == "Invalid credentials":
                return ErrorResponse(
                    ErrorCode.INVALID_CREDENTIALS,
                    http_status=status.HTTP_400_BAD_REQUEST,
                )
            elif msg == "User account is disabled":
                return ErrorResponse(
                    ErrorCode.USER_ACCOUNT_DISABLED,
                    http_status=status.HTTP_400_BAD_REQUEST,
                )
            elif msg == "Must include username and password":
                return ErrorResponse(
                    ErrorCode.MISSING_USERNAME_PASSWORD,
                    http_status=status.HTTP_400_BAD_REQUEST,
                )
        return ErrorResponse(
            "VALIDATION_ERROR",
            reason=str(errors),
            http_status=status.HTTP_400_BAD_REQUEST,
        )

    @action(
        detail=False,
        methods=["post"],
        permission_classes=[IsAuthenticated],
        url_path="logout",
    )
    def logout(self, request):
        """Logout user by blacklisting refresh token(s)"""
        try:
            refresh_token = request.data.get("refresh_token")
            logout_all = request.data.get("logout_all", False)

            if logout_all:
                # Blacklist all refresh tokens for this user (useful for single-user app)
                from rest_framework_simplejwt.token_blacklist.models import (
                    OutstandingToken,
                )

                tokens = OutstandingToken.objects.filter(user=request.user)
                blacklisted_count = 0

                for token in tokens:
                    try:
                        RefreshToken(token.token).blacklist()
                        blacklisted_count += 1
                    except Exception:
                        continue  # Token might already be blacklisted or invalid

                return Response(
                    {
                        "message": "Logout from all devices successful",
                        "blacklisted_tokens": blacklisted_count,
                    },
                    status=status.HTTP_200_OK,
                )

            elif refresh_token:
                # Blacklist specific refresh token
                token = RefreshToken(refresh_token)
                token.blacklist()
                return Response(
                    {"message": "Logout successful"}, status=status.HTTP_200_OK
                )
            else:
                return ErrorResponse(
                    ErrorCode.INVALID_LOGOUT_REQUEST,
                    http_status=status.HTTP_400_BAD_REQUEST,
                    extra={
                        "example": {
                            "refresh_token": "your_refresh_token",
                            "logout_all": True,
                        },
                    },
                )
        except Exception as e:
            logger.error("Logout error: %s", e)
            return ErrorResponse(
                ErrorCode.LOGOUT_FAILED,
                http_status=status.HTTP_400_BAD_REQUEST,
            )
