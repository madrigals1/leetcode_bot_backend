from rest_framework.pagination import PageNumberPagination

from config import constants


class CustomPagination(PageNumberPagination):
    page_size = constants.PAGINATION_PAGE_SIZE
    page_size_query_param = "page_size"
    max_page_size = 100
