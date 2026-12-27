import json

from rest_framework.renderers import JSONRenderer


class PaginatedJSONRenderer(JSONRenderer):
    charset = "utf-8"
    object_label = "object"
    pagination_object_label = "objects"
    pagination_count_label = "count"

    def render(self, data, accepted_media_type=None, renderer_context=None):
        if data.get("results", None) is not None:
            return json.dumps(
                {
                    self.pagination_object_label: data["results"],
                    self.pagination_count_label: data["count"],
                }
            )

        if data.get("errors", None) is not None:
            return super().render(data)

        return json.dumps({self.object_label: data})
