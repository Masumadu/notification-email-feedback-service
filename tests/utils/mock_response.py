from requests.exceptions import RequestException


class MockResponse:
    def __init__(self, status_code=200, json=None, text="", content=b""):
        self.status_code = status_code
        self._json = json
        self._text = text
        self._content = content

    def json(self):
        return self._json

    @property
    def text(self):
        return self._text

    @property
    def content(self):
        return self._content


class MockSideEffects:
    # noinspection PyMethodMayBeStatic
    def mock_decode_token(self, id: str):
        return {"id": id, "preferred_username": id}

    def request_response(self, *args, **kwargs):
        return MockResponse(
            status_code=200,
            text="<?xml version='1.0' encoding='utf-8'?><messages><sms><msgid>894200a720ac98e36f14a2</msgid><phone>23324070707</phone><originalphone>+23324070707</originalphone><status>ACT</status><recd_time>2024-11-18 02:17:11</recd_time><unit_price>0.016</unit_price><num_sms>1</num_sms><total_cost>0.016</total_cost><currency>GHS</currency></sms></messages>",  # noqa
        )

    def request_exc(self, *args, **kwargs):
        raise RequestException()
