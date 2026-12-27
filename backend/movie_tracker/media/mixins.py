from rest_framework.generics import GenericAPIView


class UserContextMixin(GenericAPIView):
    """Add current user in serializers context"""

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context.update({"user": self.request.user})
        return context
