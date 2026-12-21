"""Attaching to Chrome over its DevTools port."""
import pytest

import linkedin_bots.shared.infrastructure.browser as browser


class FakeChrome:
    def __init__(self, options):
        self.options = options

    def execute_cdp_cmd(self, *args):
        return {}

    def get_log(self, kind):
        return []


@pytest.mark.parametrize("kwargs, address", [
    ({}, "127.0.0.1:9222"),
    ({"port": 9223}, "127.0.0.1:9223"),
])
def test_attaches_to_chrome_on_the_given_port(monkeypatch, kwargs, address):
    """A second Chrome, logged in to another account, listens on its own port."""
    monkeypatch.setattr(browser.webdriver, "Chrome", FakeChrome)
    driver, _ = browser.create_driver(attach_to_existing=True, **kwargs)
    assert driver.options.experimental_options["debuggerAddress"] == address
