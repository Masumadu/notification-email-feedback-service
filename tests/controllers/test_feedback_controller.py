from unittest import mock

import pytest
from quantum_notify_auth.exceptions import AppException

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

    @pytest.mark.controller
    @mock.patch("app.controllers.v1.feedback_controller.KafkaPublisher.publish_to_kafka")
    def test_callback_kafka_exc(self, mock_kafka, test_app):
        with mock.patch("quantum_notify_auth.utils.util.requests.request") as http:
            http.return_value = self.request_response()
            mock_kafka.side_effect = self.mock_kafka_exception
            result = self.feedback_controller.recipient_feedback(
                obj_data=self.feedback_test_data.feedbac_data()
            )
        assert result is None

    @pytest.mark.controller
    @mock.patch("app.tasks.kafka_recovery_task.celery.send_task")
    @mock.patch("app.controllers.v1.feedback_controller.KafkaPublisher.publish_to_kafka")
    def test_callback_celery_exc(self, mock_kafka, mock_celery, test_app):
        with mock.patch("quantum_notify_auth.utils.util.requests.request") as http:
            with pytest.raises(AppException.InternalServerException) as server_error:
                http.return_value = self.request_response()
                mock_kafka.side_effect = self.mock_kafka_exception
                mock_celery.side_effect = self.mock_amp_exception
                self.feedback_controller.recipient_feedback(
                    obj_data=self.feedback_test_data.feedbac_data()
                )
        assert server_error.value.status_code == 500
