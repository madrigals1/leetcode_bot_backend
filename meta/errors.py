from django.http import Http404
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler

from leetcode.graphql.exceptions import LeetcodeUserDoesNotExist


class UserNotFoundInDatabase(Http404):
    pass


class UserNotFoundInChannel(Http404):
    pass


class ErrorCode:
    USER_REFRESH_FAILED = "USER_REFRESH_FAILED"
    ADD_USER_TO_CHANNEL_FAILED = "ADD_USER_TO_CHANNEL_FAILED"
    USER_NOT_FOUND = "USER_NOT_FOUND"
    CHANNEL_NOT_FOUND = "CHANNEL_NOT_FOUND"
    AVATAR_RETRIEVAL_FAILED = "AVATAR_RETRIEVAL_FAILED"
    INVALID_LOGOUT_REQUEST = "INVALID_LOGOUT_REQUEST"
    LOGOUT_FAILED = "LOGOUT_FAILED"
    INVALID_CREDENTIALS = "INVALID_CREDENTIALS"
    USER_ACCOUNT_DISABLED = "USER_ACCOUNT_DISABLED"
    MISSING_USERNAME_PASSWORD = "MISSING_USERNAME_PASSWORD"
    TELEGRAM_USER_HAS_NO_TRACK = "TELEGRAM_USER_HAS_NO_TRACK"
    SUBSCRIPTION_ALREADY_EXISTS = "SUBSCRIPTION_ALREADY_EXISTS"
    SUBSCRIPTION_NOT_FOUND = "SUBSCRIPTION_NOT_FOUND"
    USER_NOT_FOUND_IN_LEETCODE = "USER_NOT_FOUND_IN_LEETCODE"
    USER_NOT_FOUND_IN_DATABASE = "USER_NOT_FOUND_IN_DATABASE"
    USER_ALREADY_IN_CHANNEL = "USER_ALREADY_IN_CHANNEL"
    USER_NOT_FOUND_IN_CHANNEL = "USER_NOT_FOUND_IN_CHANNEL"
    USER_ALREADY_TRACKED = "USER_ALREADY_TRACKED"
    DATA_NOT_FOUND = "DATA_NOT_FOUND"
    INVALID_PERIOD = "INVALID_PERIOD"


_ERROR_MESSAGES = {
    ErrorCode.USER_REFRESH_FAILED: "Failed to refresh user",
    ErrorCode.ADD_USER_TO_CHANNEL_FAILED: "Failed to add user to channel",
    ErrorCode.USER_NOT_FOUND: "User not found",
    ErrorCode.CHANNEL_NOT_FOUND: "Channel not found",
    ErrorCode.AVATAR_RETRIEVAL_FAILED: "Failed to retrieve avatar",
    ErrorCode.INVALID_LOGOUT_REQUEST: "Either 'refresh_token' or 'logout_all: true' is required",
    ErrorCode.LOGOUT_FAILED: "Invalid token or logout failed",
    ErrorCode.INVALID_CREDENTIALS: "Invalid credentials",
    ErrorCode.USER_ACCOUNT_DISABLED: "User account is disabled",
    ErrorCode.MISSING_USERNAME_PASSWORD: "Must include username and password",
    ErrorCode.TELEGRAM_USER_HAS_NO_TRACK: "You are not tracking any LeetCode account in this chat",
    ErrorCode.SUBSCRIPTION_ALREADY_EXISTS: "Subscription already exists",
    ErrorCode.SUBSCRIPTION_NOT_FOUND: "Subscription not found",
    ErrorCode.USER_NOT_FOUND_IN_LEETCODE: "User not found on LeetCode",
    ErrorCode.USER_NOT_FOUND_IN_DATABASE: "User not found in database",
    ErrorCode.USER_ALREADY_IN_CHANNEL: "User is already in this channel",
    ErrorCode.USER_NOT_FOUND_IN_CHANNEL: "User not found in channel",
    ErrorCode.USER_ALREADY_TRACKED: "Already being tracked",
    ErrorCode.DATA_NOT_FOUND: "Data not found",
    ErrorCode.INVALID_PERIOD: "Period must be one of week, month, 3_months",
}


class ErrorResponse(Response):
    def __init__(
        self,
        error_code,
        reason=None,
        http_status=status.HTTP_400_BAD_REQUEST,
        extra=None,
    ):
        data = {
            "error": error_code,
            "reason": reason or _ERROR_MESSAGES.get(error_code, "An error occurred"),
        }
        if extra:
            data.update(extra)
        super().__init__(data, status=http_status)


def custom_exception_handler(exc, context):
    if isinstance(exc, LeetcodeUserDoesNotExist):
        return ErrorResponse(
            ErrorCode.USER_NOT_FOUND_IN_LEETCODE,
            reason=exc.message,
            http_status=status.HTTP_404_NOT_FOUND,
        )

    if isinstance(exc, UserNotFoundInDatabase):
        return ErrorResponse(
            ErrorCode.USER_NOT_FOUND_IN_DATABASE,
            reason=str(exc),
            http_status=status.HTTP_404_NOT_FOUND,
        )

    if isinstance(exc, UserNotFoundInChannel):
        return ErrorResponse(
            ErrorCode.USER_NOT_FOUND_IN_CHANNEL,
            reason=str(exc),
            http_status=status.HTTP_404_NOT_FOUND,
        )

    response = exception_handler(exc, context)

    if response is not None and isinstance(exc, Http404):
        response.data = {
            "error": ErrorCode.DATA_NOT_FOUND,
            "reason": str(exc),
        }

    return response
