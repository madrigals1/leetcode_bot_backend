import os
from datetime import timedelta
from pathlib import Path

from config import constants
from utils.misc import only_truthy

BASE_DIR = Path(__file__).resolve().parent.parent
SECRET_KEY = constants.DJANGO_SECRET_KEY
DEBUG = constants.DEBUG
CSRF_TRUSTED_ORIGINS = constants.CSRF_TRUSTED_ORIGINS
ALLOWED_HOSTS = constants.ALLOWED_HOSTS
APPEND_SLASH = True

# Production HTTPS & security headers (leave SSL redirect to the reverse proxy
# so internal Docker-network HTTP calls and health checks keep working)
SECURE_CONTENT_TYPE_NOSNIFF = True
if not DEBUG:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = 31536000
    SECURE_HSTS_INCLUDE_SUBDOMAINS = False

# Sentry
if constants.SENTRY_DSN:
    import sentry_sdk
    from sentry_sdk.integrations.django import DjangoIntegration

    sentry_sdk.init(
        dsn=constants.SENTRY_DSN,
        integrations=[DjangoIntegration()],
        traces_sample_rate=0.25,
        profiles_sample_rate=0.25,
        environment="production" if not DEBUG else "development",
        send_default_pii=constants.SENTRY_SEND_DEFAULT_PII,
    )

# CORS
CORS_ALLOW_ALL_ORIGINS = constants.CORS_ALLOW_ALL_ORIGINS
CORS_ALLOWED_ORIGINS = constants.CORS_ALLOWED_ORIGINS
CORS_ALLOW_METHODS = constants.CORS_ALLOW_METHODS

# Application definition
INSTALLED_APPS = only_truthy(
    [
        "django.contrib.admin",
        "django.contrib.auth",
        "django.contrib.contenttypes",
        "django.contrib.sessions",
        "django.contrib.messages",
        "django.contrib.staticfiles",
        # Plugins
        "rest_framework",
        "rest_framework_simplejwt",
        "rest_framework_simplejwt.token_blacklist",
        "corsheaders",
        "django_apscheduler",
        "django_filters",
        "debug_toolbar" if constants.ENABLE_DJANGO_DEBUG_TOOLBAR else "",
        # Apps
        "user",
        "channel",
        "daily_stats",
        "subscription",
        "scheduler",
        "contest",
        "notification",
        "admin",
    ]
)

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": only_truthy(
        [
            "rest_framework_simplejwt.authentication.JWTAuthentication",
            (
                "rest_framework.authentication.SessionAuthentication"
                if constants.ENABLE_BROWSABLE_API_LOGIN
                else ""
            ),
        ]
    ),
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.IsAuthenticated"],
    "DEFAULT_FILTER_BACKENDS": ["django_filters.rest_framework.DjangoFilterBackend"],
    "DEFAULT_THROTTLE_RATES": {
        "auth": constants.AUTH_THROTTLE_RATE,
    },
    "NUM_PROXIES": constants.NUM_PROXIES,
    "EXCEPTION_HANDLER": "meta.errors.custom_exception_handler",
}

# JWT Settings
SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(days=1),  # 24 hours for single-user API
    "REFRESH_TOKEN_LIFETIME": timedelta(
        days=36500
    ),  # ~100 years (effectively permanent)
    "ROTATE_REFRESH_TOKENS": False,
    "BLACKLIST_AFTER_ROTATION": False,
    "UPDATE_LAST_LOGIN": False,
    "ALGORITHM": "HS256",
    "SIGNING_KEY": SECRET_KEY,
    "VERIFYING_KEY": None,
    "AUDIENCE": None,
    "ISSUER": None,
    "JWK_URL": None,
    "LEEWAY": 0,
    "AUTH_HEADER_TYPES": ("Bearer",),
    "AUTH_HEADER_NAME": "HTTP_AUTHORIZATION",
    "USER_ID_FIELD": "id",
    "USER_ID_CLAIM": "user_id",
    "USER_AUTHENTICATION_RULE": "rest_framework_simplejwt.authentication.default_user_authentication_rule",
    "AUTH_TOKEN_CLASSES": ("rest_framework_simplejwt.tokens.AccessToken",),
    "TOKEN_TYPE_CLAIM": "token_type",
    "TOKEN_USER_CLASS": "rest_framework_simplejwt.models.TokenUser",
    "JTI_CLAIM": "jti",
    "SLIDING_TOKEN_REFRESH_EXP_CLAIM": "refresh_exp",
    "SLIDING_TOKEN_LIFETIME": timedelta(minutes=5),
    "SLIDING_TOKEN_REFRESH_LIFETIME": timedelta(
        days=36500
    ),  # Also set sliding token refresh to be long-lived
}

MIDDLEWARE = only_truthy(
    [
        "django.middleware.security.SecurityMiddleware",
        "django.contrib.sessions.middleware.SessionMiddleware",
        "corsheaders.middleware.CorsMiddleware",
        "django.middleware.common.CommonMiddleware",
        "django.middleware.csrf.CsrfViewMiddleware",
        (
            "debug_toolbar.middleware.DebugToolbarMiddleware"
            if constants.ENABLE_DJANGO_DEBUG_TOOLBAR
            else ""
        ),
        "django.contrib.auth.middleware.AuthenticationMiddleware",
        "django.contrib.messages.middleware.MessageMiddleware",
        "django.middleware.clickjacking.XFrameOptionsMiddleware",
    ]
)

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

INTERNAL_IPS = ["127.0.0.1"]

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql_psycopg2",
        "NAME": constants.POSTGRES_DB_NAME,
        "USER": constants.POSTGRES_DB_USER,
        "PASSWORD": constants.POSTGRES_PASSWORD,
        "HOST": constants.POSTGRES_HOST,
        "PORT": constants.POSTGRES_PORT,
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]

LANGUAGE_CODE = "en-us"

TIME_ZONE = "UTC"

USE_I18N = True

USE_TZ = True

STATIC_URL = constants.STATIC_URL
STATIC_ROOT = os.path.join(BASE_DIR, "staticfiles")

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# APScheduler
APSCHEDULER_DATETIME_FORMAT = "N j, Y, f:s a"
APSCHEDULER_RUN_NOW_TIMEOUT = 25  # Seconds
SCHEDULER_IS_ACTIVE = constants.SCHEDULER_IS_ACTIVE

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "simple": {
            "format": "{levelname} {asctime} {module} {message}",
            "style": "{",
        },
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "simple",
        },
    },
    "root": {
        "handlers": ["console"],
        "level": "INFO",
    },
}
