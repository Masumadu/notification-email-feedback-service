from amqp import exceptions as amq_exc
from quantum_notify_auth.exceptions import AppException
from requests.exceptions import RequestException


class MockResponse:
    def __init__(self, status_code=200, json=None, text="", content=b"", headers=None):
        self.status_code = status_code
        self._json = json
        self._text = text
        self._content = content
        self._headers = headers

    def json(self):
        return self._json

    @property
    def headers(self):
        return self._headers


class MockSideEffects:
    def request_response(self, *args, **kwargs):
        return MockResponse(
            status_code=200,
            headers={"Content-Type": "application/json"},
            text="<?xml version='1.0' encoding='utf-8'?><messages><sms><msgid>894200a720ac98e36f14a2</msgid><phone>23324070707</phone><originalphone>+23324070707</originalphone><status>ACT</status><recd_time>2024-11-18 02:17:11</recd_time><unit_price>0.016</unit_price><num_sms>1</num_sms><total_cost>0.016</total_cost><currency>GHS</currency></sms></messages>",  # noqa
        )

    def request_exc(self, *args, **kwargs):
        raise RequestException()

    # noinspection PyMethodMayBeStatic
    def mock_kafka_exception(self, *args, **kwargs):
        raise AppException.BadRequestException(error_message="kafka error")

    # noinspection PyMethodMayBeStatic
    def mock_amp_exception(self, *args, **kwargs):
        raise amq_exc.AMQPError("celery error")
