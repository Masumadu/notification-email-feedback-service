from collections import defaultdict

from fastapi import status
from fastapi.logger import logger

from app.constants import EMAIL_CALLBACK_RESPONSE
from app.core.exceptions import AppException
from app.producer import KafkaPublisher
from app.utils import http_request_with_exc_handler


class FeedbackController:
    def recipient_feedback(self, obj_data: dict):
        feedbacks = obj_data.get("feedback")
        data = self.feedback_data(feedbacks)
        callback_data = self.request_data(obj_data.get("email_id"), data)
        return self.call_webhook(
            obj_data.get("user_id"),
            obj_data.get("email_id"),
            obj_data.get("webhook_url"),
            callback_data,
        )

    def feedback_data(self, feedbacks: list):
        webhook_data = defaultdict(set)
        for feedback in feedbacks:
            webhook_data[feedback.get("status")].add(feedback.get("email"))
        return webhook_data

    # noinspection PyMethodMayBeStatic
    def request_data(self, email_id: str, data: dict):
        return {
            "email_id": email_id,
            "mail_statuses": [
                {"status": key, "email": list(values)} for key, values in data.items()
            ],
        }

    # noinspection PyMethodMayBeStatic
    def call_webhook(self, user_id: str, email_id: str, url: str, callback_data: dict):
        result = http_request_with_exc_handler(
            url=url, method="post", json=callback_data, raise_exc=False
        )
        if isinstance(result, str):
            data = {"status": status.HTTP_500_INTERNAL_SERVER_ERROR, "error": result}
        else:
            data = {
                "status": result.status_code,
                "success": True if result.status_code == status.HTTP_200_OK else False,
            }
        self.publish_feedback(user_id=user_id, email_id=email_id, url=url, data=data)
        return None

    def publish_feedback(self, user_id: str, email_id: str, url: str, data: dict):
        from app.tasks import retry_task

        message = {
            "data": {"email_id": email_id, "user_id": user_id, "url": url, **data},
            "metadata": {"topic": EMAIL_CALLBACK_RESPONSE},
        }
        try:
            KafkaPublisher.publish_to_kafka(topic=EMAIL_CALLBACK_RESPONSE, value=message)
        except AppException.BadRequestException:
            retry_task(data=message)
            logger.error(f"FeedbackPublishError{email_id, data}")
