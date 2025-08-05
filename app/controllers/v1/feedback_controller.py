from collections import defaultdict

from fastapi import status
from quantum_notify_auth.constants import EMAIL_CALLBACK_RESPONSE, KAFKA_RECOVERY_QUEUE
from quantum_notify_auth.exceptions import AppException, error_log
from quantum_notify_auth.utils import http_request_with_exc_handler

from app.producer import KafkaPublisher


class FeedbackController:
    def recipient_feedback(self, obj_data: dict):
        feedbacks = obj_data.get("feedback")
        data = self.feedback_data(feedbacks)
        callback_data = self.request_data(obj_data.get("email_id"), data)
        return self.call_webhook(
            user_id=obj_data.get("user_id"),
            email_id=obj_data.get("email_id"),
            url=obj_data.get("webhook_url"),
            count_=len(feedbacks),
            callback_data=callback_data,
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
    def call_webhook(
        self, user_id: str, email_id: str, url: str, count_: int, callback_data: dict
    ):
        resp_status, resp_data = http_request_with_exc_handler(
            url=url, method="post", json=callback_data, raise_exc=False
        )
        if resp_status == status.HTTP_200_OK:
            data = {"status": resp_status, "success": True, "comment": resp_data}
        else:
            data = {"status": resp_status, "success": False, "error": resp_data}
        self.publish_feedback(
            user_id=user_id, email_id=email_id, url=url, count_=count_, data=data
        )
        return None

    def publish_feedback(
        self, user_id: str, email_id: str, url: str, count_: int, data: dict
    ):
        from app.tasks import send_to_recovery_queue

        message = {
            "data": {
                "email_id": email_id,
                "user_id": user_id,
                "url": url,
                "feedback_count": count_,
                **data,
            },
            "metadata": {"topic": EMAIL_CALLBACK_RESPONSE},
        }
        try:
            KafkaPublisher.publish_to_kafka(topic=EMAIL_CALLBACK_RESPONSE, value=message)
        except AppException.BadRequestException:
            send_to_recovery_queue(data=message, queue=KAFKA_RECOVERY_QUEUE)
            error_log(f"FeedbackPublishError{email_id, data}")
