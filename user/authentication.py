from django.conf import settings
from django.core.cache import cache
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError
from rest_framework_simplejwt.tokens import UntypedToken


class CustomJWTAuthentication(JWTAuthentication):
    """
    Custom JWT Authentication that checks for blacklisted access tokens
    """

    def get_validated_token(self, raw_token):
        """
        Validates an encoded JSON web token and returns a validated token
        wrapper object, but also checks if the token is blacklisted.
        """
        # First, validate the token normally
        validated_token = super().get_validated_token(raw_token)

        # Check if this specific access token is blacklisted
        token_id = validated_token.get("jti")  # Get token ID
        if token_id and self.is_token_blacklisted(token_id):
            raise InvalidToken("Token is blacklisted")

        return validated_token

    def is_token_blacklisted(self, token_id):
        """
        Check if a token ID is in the blacklist.
        Using cache for performance.
        """
        cache_key = f"blacklisted_access_token:{token_id}"
        return cache.get(cache_key, False)

    @staticmethod
    def blacklist_access_token(raw_token):
        """
        Add an access token to the blacklist
        """
        try:
            # Decode the token to get its ID and expiration
            token = UntypedToken(raw_token)
            token_id = token.get("jti")
            exp = token.get("exp")

            if token_id:
                # Calculate how long to keep in cache (until token expires)
                import time

                ttl = (
                    max(0, exp - int(time.time()))
                    if exp
                    else settings.SIMPLE_JWT["ACCESS_TOKEN_LIFETIME"].total_seconds()
                )

                cache_key = f"blacklisted_access_token:{token_id}"
                cache.set(cache_key, True, timeout=int(ttl))
                return True
        except (TokenError, KeyError):
            pass
        return False
