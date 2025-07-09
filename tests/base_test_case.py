import os

import pytest
from fastapi.testclient import TestClient
from quantum_notify_auth import constants

from app.controllers.v1 import FeedbackController
from tests.data import FeedbackTestData
from tests.utils import MockSideEffects


@pytest.mark.usefixtures("app")
class BaseTestCase(MockSideEffects):
    @pytest.fixture
    def test_app(self, app, mocker):
        assert (
            os.getenv("APP_ENV") == constants.TESTING_ENVIRONMENT
        ), "set APP_ENV=testing"
        self.access_token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkpvaG4gRG9lIiwiaWF0IjoxNTE2MjM5MDIyfQ.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c"  # noqa: E501
        self.refresh_token = self.access_token
        self.headers = {"Authorization": f"Bearer {self.access_token}"}
        test_client = TestClient(app)
        self.setup_test_data()
        self.instantiate_classes()
        self.setup_patches(mocker)
        yield test_client

    def setup_test_data(self):
        self.feedback_test_data = FeedbackTestData()

    def instantiate_classes(self):
        self.feedback_controller = FeedbackController()

    def setup_patches(self, mocker, **kwargs):
        mocker.patch("quantum_notify_auth.log.MailHandler.send_mail")
        mocker.patch(
            "app.controllers.v1.feedback_controller.KafkaPublisher.publish_to_kafka"
        )
        mocker.patch("app.tasks.kafka_recovery_task.celery")
