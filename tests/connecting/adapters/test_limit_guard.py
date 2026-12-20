"""The weekly-limit guard: its dialogs, its toast, HTTP 429 and refused invites."""
import json
from pathlib import Path
from unittest import mock

from lxml import html

from linkedin_bots.connecting.adapters.selenium import limit_guard as guard_module
from linkedin_bots.connecting.adapters.selenium.limit_guard import SeleniumLimitGuard


class FakeDriver:
    """Shows the hard-limit dialog, the close-to-limit warning, the limit toast,
    or none; serves response bodies by request id."""

    def __init__(self, dialog=None, perf=(), bodies=None):
        self.dialog = dialog
        self.perf = list(perf)
        self.bodies = bodies or {}
        self.clicked = 0

    def find_elements(self, by, xpath):
        if self.dialog == "toast":
            return TOAST_DOM.xpath(xpath)
        if self.dialog == "reached" and "reached the weekly" in xpath:
            return ["h2"]
        if self.dialog == "close" and "close to the weekly" in xpath:
            return ["h2"]
        return []

    def find_element(self, by, xpath):
        return "got-it"

    def execute_script(self, script, *args):
        self.clicked += 1

    def get_log(self, kind):
        entries, self.perf = self.perf, []
        return entries

    def execute_cdp_cmd(self, cmd, params):
        assert cmd == "Network.getResponseBody"
        return {"body": self.bodies[params["requestId"]], "base64Encoded": False}


FIXTURES = Path(__file__).parents[2] / "fixtures" / "connecting"
#: What LinkedIn's add-connection action answered once the weekly quota was spent.
REFUSED_BODY = (FIXTURES / "add-connection-weekly-limit.txt").read_text(encoding="utf-8")
TOAST_TEXT = ("Your invitation to Amanda was not sent because you have reached "
              "the weekly limit for connection invitations. Please try again next week")
TOAST_DOM = html.fromstring(
    f'<div role="alert"><div><p>{TOAST_TEXT}</p></div><button>Dismiss</button></div>')
ADD_CONNECTION_URL = ("https://www.linkedin.com/flagship-web/rsc-action/actions/server-request"
                      "?sduiid=com.linkedin.sdui.requests.mynetwork.addaAddConnection"
                      "&parentSpanId=yqV%2FaXW3Po4%3D")


def _guard(driver, confirm=lambda question: False, auto_continue=False, perf_logging=False):
    return SeleniumLimitGuard(driver, perf_logging, confirm, auto_continue=auto_continue)


def _check(guard):
    with mock.patch.object(guard_module.time, "sleep", lambda s: None):
        return guard.check()


def test_no_dialog_lets_the_run_go_on():
    assert _check(_guard(FakeDriver())) is True


def test_the_weekly_limit_reached_stops_the_run():
    driver = FakeDriver("reached")
    assert _check(_guard(driver, confirm=lambda q: True, auto_continue=True)) is False
    assert driver.clicked == 1


def test_the_weekly_limit_toast_stops_the_run():
    assert _check(_guard(FakeDriver("toast"))) is False


def test_close_to_the_limit_asks_and_honours_the_answer():
    assert _check(_guard(FakeDriver("close"), confirm=lambda q: True)) is True
    assert _check(_guard(FakeDriver("close"), confirm=lambda q: False)) is False


def test_auto_continue_goes_on_past_the_warning_without_asking():
    def never_asked(question):
        raise AssertionError("must not prompt")

    driver = FakeDriver("close")
    assert _check(_guard(driver, confirm=never_asked, auto_continue=True)) is True
    assert driver.clicked == 1


def _response(status, url="https://www.linkedin.com/voyager/api/verifyQuotaAndCreate",
              request_id="1"):
    return {"message": json.dumps({"message": {
        "method": "Network.responseReceived",
        "params": {"requestId": request_id,
                   "response": {"url": url, "status": status, "headers": {}}}}})}


def _finished(request_id="1"):
    return {"message": json.dumps({"message": {
        "method": "Network.loadingFinished", "params": {"requestId": request_id}}})}


def test_a_429_from_the_invite_endpoint_is_a_rate_limit():
    guard = _guard(FakeDriver(perf=[_response(429)]), perf_logging=True)
    assert guard.detect_rate_limit_429(wait=0) is True


def test_a_successful_invite_response_is_not():
    guard = _guard(FakeDriver(perf=[_response(200)]), perf_logging=True)
    assert guard.detect_rate_limit_429(wait=0) is False


def test_without_performance_logging_nothing_is_detected():
    assert _guard(FakeDriver(perf=[_response(429)])).rate_limited() is False


def test_a_429_from_the_add_connection_action_is_a_rate_limit():
    guard = _guard(FakeDriver(perf=[_response(429, ADD_CONNECTION_URL)]), perf_logging=True)
    assert guard.detect_rate_limit_429(wait=0) is True


def test_an_add_connection_answer_refusing_for_the_weekly_limit_stops_the_run():
    driver = FakeDriver(perf=[_response(200, ADD_CONNECTION_URL), _finished()],
                        bodies={"1": REFUSED_BODY})
    assert _guard(driver, perf_logging=True).detect_rate_limit_429(wait=0) is True


def test_an_add_connection_answer_without_the_refusal_is_not():
    driver = FakeDriver(perf=[_response(200, ADD_CONNECTION_URL), _finished()],
                        bodies={"1": '1:[]\n0:{"states":[],"response":{"errors":[]}}'})
    assert _guard(driver, perf_logging=True).detect_rate_limit_429(wait=0) is False


def test_a_refusal_is_read_only_once_its_body_has_finished_loading():
    driver = FakeDriver(perf=[_response(200, ADD_CONNECTION_URL)])
    assert _guard(driver, perf_logging=True).detect_rate_limit_429(wait=0) is False
