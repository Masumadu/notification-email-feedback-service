from unittest import mock

import pytest

from tests.base_test_case import BaseTestCase


class TestFeedbackController(BaseTestCase):
    @pytest.mark.controller
    def test_request_callback(self, test_app):
        with mock.patch("quantum_notify_auth.utils.util.requests.request") as http:
            http.return_value = self.request_response()
            result = self.feedback_controller.recipient_feedback(
                obj_data=self.feedback_test_data.feedbac_data()
            )
        assert result is None

    @pytest.mark.controller
    def test_callback_exc(self, test_app):
        with mock.patch("quantum_notify_auth.utils.util.requests.request") as http:
            http.side_effect = self.request_exc
            result = self.feedback_controller.recipient_feedback(
                obj_data=self.feedback_test_data.feedbac_data()
            )
        assert result is None
