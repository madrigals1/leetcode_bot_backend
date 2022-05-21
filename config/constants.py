import os

from dotenv import load_dotenv

from utils.misc import str_to_bool

load_dotenv()

# Django
DJANGO_SECRET_KEY = os.getenv("DJANGO_SECRET_KEY")
DEBUG = str_to_bool(os.getenv("DEBUG", ""))
ALLOWED_HOSTS = os.getenv("ALLOWED_HOSTS", "").split(",")
CSRF_TRUSTED_ORIGINS = os.getenv("CSRF_TRUSTED_ORIGINS", "").split(",")

# CORS
CORS_ALLOW_ALL_ORIGINS = str_to_bool(os.getenv("CORS_ALLOW_ALL_ORIGINS", ""))
CORS_ALLOWED_ORIGINS = os.getenv("CORS_ALLOWED_ORIGINS", "").split(",")
CORS_ALLOW_METHODS = os.getenv("CORS_ALLOW_METHODS", "").split(",")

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
