import logging

from django.contrib.auth import get_user_model
from django.db.models import Model, QuerySet
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiResponse, extend_schema
from rest_framework import filters, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.generics import (
    CreateAPIView,
    ListAPIView,
    ListCreateAPIView,
    RetrieveAPIView,
    RetrieveDestroyAPIView,
    get_object_or_404,
)
from rest_framework.permissions import AllowAny, IsAdminUser, IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle

from movie_tracker.core.exceptions import openapi_example_from_api_exception
from movie_tracker.users.models import User as UserModel
from movie_tracker_config.contants import CeleryQueues

from . import tasks
from .exceptions import InvalidIMDBId, SubscriptionAlreadyExists, SubscriptionNotAllowedForMediaType
from .mixins import UserContextMixin
from .models import MediaItem, Subscription
from .serializer import MediaItemSerializer, SearchRequestSerializer, SubscriptionSerializer

logger = logging.getLogger(__name__)

User: type[UserModel | Model] = get_user_model()


class MediaListView(ListAPIView):
    """Get a list of upcoming  items"""

    permission_classes = [AllowAny]
    queryset = MediaItem.subscribed_and_unreleased_objects.all()
    serializer_class = MediaItemSerializer


class MediaDetailView(RetrieveAPIView):
    """Get details of media item"""

    permission_classes = [AllowAny]
    queryset = MediaItem.objects.all()
    serializer_class = MediaItemSerializer


@extend_schema(
    responses={
        status.HTTP_200_OK: SearchRequestSerializer,
        status.HTTP_400_BAD_REQUEST: OpenApiResponse(
            response=OpenApiTypes.OBJECT,
            examples=[
                openapi_example_from_api_exception(InvalidIMDBId()),
            ],
        ),
    },
)
class SearchView(CreateAPIView):
    """Search for media items"""

    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "search"
    serializer_class = SearchRequestSerializer

    def post(self, request, *args, **kwargs):
        serializer = SearchRequestSerializer(data=request.data)
        if serializer.is_valid(raise_exception=True):
            response_serializer = serializer.search()
            return Response(response_serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class SubscriptionListCreateView(UserContextMixin, ListCreateAPIView):
    """Get or Create subscriptions for current user"""

    permission_classes = [IsAuthenticated]
    serializer_class = SubscriptionSerializer
    filter_backends = [filters.OrderingFilter, filters.SearchFilter]
    ordering_fields = ["media__title", "media__release_date"]
    ordering = ["-media__release_date", "media__title"]
    search_fields = ["media__title"]

    def get_queryset(self) -> QuerySet:
        user: UserModel = self.request.user  # type: ignore # Because it's always an authenticated user
        return Subscription.objects.filter(user=user).select_related("media", "media__show")

    @extend_schema(
        responses={
            status.HTTP_201_CREATED: SubscriptionSerializer,
            status.HTTP_400_BAD_REQUEST: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                examples=[
                    openapi_example_from_api_exception(SubscriptionAlreadyExists()),
                    openapi_example_from_api_exception(SubscriptionNotAllowedForMediaType()),
                ],
            ),
        },
    )
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)


class SubscriptionDetailView(UserContextMixin, RetrieveDestroyAPIView):
    """Get or Delete subscription for current user"""

    permission_classes = [IsAuthenticated]
    serializer_class = SubscriptionSerializer
    lookup_field = "uuid"

    def get_queryset(self) -> QuerySet:
        user: UserModel = self.request.user  # type: ignore # Because it's always an authenticated user
        return Subscription.objects.filter(user=user)


@extend_schema(request=None, responses={status.HTTP_204_NO_CONTENT: None})
@api_view(["POST"])
@permission_classes([IsAdminUser])
def submit_check_metadata_job(request, imdb_id: str | None = None):
    if imdb_id is None:
        tasks.check_unreleased.s().apply_async()
    else:
        media_item = get_object_or_404(MediaItem, imdb_id=imdb_id)
        tasks.get_new_metadata.s(imdb_id=media_item.imdb_id).apply_async(queue=CeleryQueues.HIGH_PRIORITY)
    return Response(status=status.HTTP_204_NO_CONTENT)
