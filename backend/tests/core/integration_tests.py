import pytest
from django.urls import reverse
from rest_framework import status

pytestmark = pytest.mark.django_db


@pytest.mark.parametrize(
    ["test_client", "expected_status_code"],
    (
        ("api_client", status.HTTP_401_UNAUTHORIZED),
        ("client", status.HTTP_403_FORBIDDEN),
        ("client_as_staff_user", status.HTTP_200_OK),
    ),
)
def test_get_schema_verify_permission(test_client, expected_status_code, request) -> None:
    url = reverse("schema")
    client = request.getfixturevalue(test_client)

    # noinspection PyTestUnpassedFixture
    response = client.get(url)

    assert response.status_code == expected_status_code
