import os

from dotenv import load_dotenv

from utils.misc import split_list, str_to_bool

load_dotenv()


# Django
DJANGO_SECRET_KEY = os.getenv("DJANGO_SECRET_KEY")
DEBUG = str_to_bool(os.getenv("DEBUG", ""))
ALLOWED_HOSTS = ["*"] if DEBUG else split_list(os.getenv("ALLOWED_HOSTS", ""))
CSRF_TRUSTED_ORIGINS = split_list(os.getenv("CSRF_TRUSTED_ORIGINS", ""))

# CORS
CORS_ALLOW_ALL_ORIGINS = str_to_bool(os.getenv("CORS_ALLOW_ALL_ORIGINS", ""))
CORS_ALLOWED_ORIGINS = split_list(os.getenv("CORS_ALLOWED_ORIGINS", ""))
CORS_ALLOW_METHODS = split_list(os.getenv("CORS_ALLOW_METHODS", ""))

# Postgres
POSTGRES_DB_NAME = os.getenv("POSTGRES_DB_NAME")
POSTGRES_DB_USER = os.getenv("POSTGRES_DB_USER")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD")
POSTGRES_HOST = os.getenv("POSTGRES_HOST")
POSTGRES_PORT = os.getenv("POSTGRES_PORT")

# Pagination
PAGINATION_PAGE_SIZE = int(os.getenv("PAGINATION_PAGE_SIZE", "10"))

# LeetCode
LEETCODE_URL = os.getenv("LEETCODE_URL", "https://leetcode.com")
LEETCODE_REFRESH_TIME_IN_MINUTES = int(
    os.getenv("LEETCODE_REFRESH_TIME_IN_MINUTES", "15")
)

# Kontests
KONTESTS_URL = os.getenv("KONTEST_URL", "https://kontests.net/api/v1")
NEAREST_X_MINUTES_TO_SHOW_CONTESTS = int(
    os.getenv("NEAREST_X_MINUTES_TO_SHOW_CONTESTS", "1440")
)


# Emoji
class Emoji:
    ABACUS = "🧮"
    ERROR = "❗"
    CROSS_MARK = "❌"
    SUCCESS = "✅"
    WAITING = "⏳"
    COOL = "😎"
    WASTEBASKET = "🗑️"
    CHART = "📊"
    PERSON = "👤"
    CLIPBOARD = "📋"
    BACK_ARROW = "🔙"
    GREEN_CIRCLE = "🟢"
    YELLOW_CIRCLE = "🟡"
    RED_CIRCLE = "🔴"
    BLUE_CIRCLE = "🔵"
    BLUE_DIAMOND = "🔷"
    HEART = "💚"
    ROFL = "🤣"
    CRY = "😢"
    SWEAR = "🤬"
    THINK = "🤔"
    FEAR = "😱"
    PROGRAMMER = "👨‍💻"
    BELL = "🔔"
    SKULL = "💀"


SUBMISSION_STATUS_MAP = {
    "Accepted": f"{Emoji.HEART} Accepted",
    "Runtime Error": f"{Emoji.ROFL} Runtime Error",
    "Compile Error": f"{Emoji.ROFL} Compile Error",
    "Wrong Answer": f"{Emoji.SKULL} Wrong Answer",
    "Time Limit Exceeded": f"{Emoji.SWEAR} Time Limit Exceeded",
    "Memory Limit Exceeded": f"{Emoji.THINK} Memory Limit Exceeded",
    "Output Limit Exceeded": f"{Emoji.FEAR} Output Limit Exceeded",
}


class Cumulative:
    EASY_POINTS = float(os.getenv("CML_EASY_POINTS", "1"))
    MEDIUM_POINTS = float(os.getenv("CML_MEDIUM_POINTS", "2"))
    HARD_POINTS = float(os.getenv("CML_HARD_POINTS", "3"))


# Scheduler
SCHEDULER_IS_ACTIVE = str_to_bool(os.getenv("SCHEDULER_IS_ACTIVE", "True"))
SCHEDULER_RUN_IMMEDIATE = SCHEDULER_IS_ACTIVE and str_to_bool(
    os.getenv("SCHEDULER_RUN_IMMEDIATE", "False")
)
SCHEDULER_IS_KONTESTS_ACTIVE = str_to_bool(
    os.getenv("SCHEDULER_IS_KONTESTS_ACTIVE", "True")
)

# Debugging
ENABLE_DJANGO_DEBUG_TOOLBAR = DEBUG and str_to_bool(
    os.getenv("ENABLE_DJANGO_DEBUG_TOOLBAR", "False")
)

# Browsable API
# rest_framework.urls' login view is django.contrib.auth.views.LoginView, which
# sets a session. Without SessionAuthentication in DEFAULT_AUTHENTICATION_CLASSES
# nothing ever reads that session, so logging in just redirects back to
# "Not authenticated". Needed to use the browsable API at /api/auth/login/ from a
# browser; JWT clients (like leetcode_bot_deluxe) do not need it.
ENABLE_BROWSABLE_API_LOGIN = str_to_bool(
    os.getenv("ENABLE_BROWSABLE_API_LOGIN", "False")
)

# Sentry
SENTRY_DSN = os.getenv("SENTRY_DSN", "")
SENTRY_SEND_DEFAULT_PII = str_to_bool(os.getenv("SENTRY_SEND_DEFAULT_PII", "False"))

# Static
STATIC_URL = os.getenv("STATIC_URL", "/static/")

# Throttling
AUTH_THROTTLE_RATE = os.getenv("AUTH_THROTTLE_RATE", "10/minute")
NUM_PROXIES = int(os.getenv("NUM_PROXIES", "1"))

# Outbound HTTP
HTTP_REQUEST_TIMEOUT = float(os.getenv("HTTP_REQUEST_TIMEOUT", "15"))
