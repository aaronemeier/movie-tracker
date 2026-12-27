import math
from collections import OrderedDict
from typing import Any

from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response


class NoLinksPageNumberPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = "page_size"
    max_page_size = 100

    def paginate_queryset(self, queryset, request, view=None):
        self.page_size = self.get_page_size(request)
        return super().paginate_queryset(queryset, request, view)

    def get_paginated_response(self, data):
        return Response(
            OrderedDict(
                [
                    ("count", self.page.paginator.count),
                    ("next", self.get_next_page_number()),
                    ("previous", self.get_previous_page_number()),
                    ("page", self.page.number),
                    ("total_pages", self.get_total_pages()),
                    ("results", data),
                ]
            )
        )

    def get_next_page_number(self):
        if not self.page.has_next():
            return None
        return self.page.next_page_number()

    def get_previous_page_number(self):
        if not self.page.has_previous():
            return None
        return self.page.previous_page_number()

    def get_total_pages(self):
        count = float(self.page.paginator.count)
        page_size = self.page_size
        temp = count / page_size
        return max(math.ceil(temp), 1)

    def get_paginated_response_schema(self, schema: dict[str, Any]) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "count": {
                    "type": "integer",
                    "example": 123,
                },
                "next": {
                    "type": "integer",
                    "example": 3,
                },
                "previous": {
                    "type": "integer",
                    "example": 1,
                },
                "page": {"type": "integer", "example": 2},
                "total_pages": {"type": "integer", "example": 13},
                "results": schema,
            },
        }
