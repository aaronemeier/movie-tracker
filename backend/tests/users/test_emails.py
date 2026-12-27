import copy
import pickle
from unittest.mock import MagicMock

from movie_tracker.users.emails import ActivationEmail
from tests.factories import UserFactory


class TestActivationEmail:
    def test_email_can_be_pickled_and_sent(self, faker) -> None:
        user = UserFactory.build()
        request = MagicMock()
        email = ActivationEmail(
            request=request,
            context={
                "user": user,
                "protocol": "https",
                "domain": "localhost:8000",
            },
        )

        context = email.get_context_data()
        copy.deepcopy(context)
        # Should not raise
        pickle.dumps(context)
        email.render()
        email.send_mail([faker.email()])
