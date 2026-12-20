"""The invite modal: its outcome with the DOM helpers stubbed out, then the helpers."""
from unittest import mock

import pytest

from linkedin_bots.connecting.adapters.selenium import invite_modal as modal_module
from linkedin_bots.connecting.adapters.selenium.invite_modal import SeleniumInviteModal
from linkedin_bots.connecting.application.ports import InviteResult, InviteStatus
from tests.connecting.fakes import Node

LABEL = "Invite Ana Lima to connect"


class Guard:
    """check() answers from a script (then True); rate_limited() is fixed."""

    def __init__(self, checks=(), limited=False):
        self.checks = list(checks)
        self.limited = limited

    def check(self):
        return self.checks.pop(0) if self.checks else True

    def rate_limited(self):
        return self.limited


class _Button:
    def is_enabled(self):
        return True


def _modal(guard=None, shadow=True, email=False, buttons=True, closes=True, registers=True):
    modal = SeleniumInviteModal(driver=mock.Mock(), guard=guard or Guard(),
                                pause=lambda low, high: None)
    modal.clicked, modal.typed = [], []
    modal.find_invite_modal = lambda timeout=10: "screen" if shadow else None
    modal.modal_requires_email = lambda root: email
    modal.find_control = lambda names, **kw: _Button() if buttons else None
    modal.find_message_box = lambda **kw: _Button() if buttons else None
    modal._robust_click = lambda element, description="": modal.clicked.append(description)
    modal.fill_message_box = lambda box, text: modal.typed.append(text)
    modal.wait_modal_closed = lambda timeout=5: closes
    modal.verify_successful_invitation_sent = lambda label, full_name: registers
    modal.extract_name_from_modal = lambda root: "Ana"
    modal.dismiss_open_modal = lambda: modal.clicked.append("dismiss")
    return modal


@pytest.fixture(autouse=True)
def no_sleep():
    with mock.patch.object(modal_module.time, "sleep", lambda s: None):
        yield


def _complete(modal, name="Ana", note=lambda name: f"Olá, {name}!"):
    return modal.complete(LABEL, name, note)


def test_a_registered_invite_is_sent():
    modal = _modal()
    assert _complete(modal) == InviteResult(InviteStatus.SENT, "Ana")
    assert modal.typed == ["Olá, Ana!"] and "Send button" in modal.clicked


def test_a_429_after_send_stops_the_run():
    assert _complete(_modal(guard=Guard(limited=True))).status is InviteStatus.STOP


def test_no_modal_is_skipped_unless_the_limit_is_up():
    assert _complete(_modal(shadow=False)).status is InviteStatus.SKIPPED
    assert _complete(_modal(shadow=False, guard=Guard([False]))).status is InviteStatus.STOP


def test_the_limit_showing_once_the_modal_opens_stops_the_run():
    assert _complete(_modal(guard=Guard([False]))).status is InviteStatus.STOP


def test_an_email_gate_is_skipped_and_dismissed():
    modal = _modal(email=True)
    assert _complete(modal).status is InviteStatus.SKIPPED
    assert modal.clicked == ["dismiss"]


def test_a_modal_that_never_closes_is_unconfirmed_unless_the_limit_is_up():
    assert _complete(_modal(closes=False)).status is InviteStatus.UNCONFIRMED
    assert _complete(_modal(closes=False, guard=Guard([True, False]))).status is InviteStatus.STOP


def test_an_invite_that_did_not_register_failed_unless_the_limit_is_up():
    assert _complete(_modal(registers=False)).status is InviteStatus.FAILED
    assert _complete(_modal(registers=False, guard=Guard([True, False]))).status is InviteStatus.STOP


def test_a_missing_button_is_skipped():
    assert _complete(_modal(buttons=False)).status is InviteStatus.SKIPPED


def test_no_note_clicks_send_without_a_note():
    modal = _modal()
    assert _complete(modal, note=None).status is InviteStatus.SENT
    assert modal.clicked == ["Send without a note button"] and modal.typed == []


def test_an_unknown_name_is_read_from_the_modal():
    modal = _modal()
    assert _complete(modal, name=None) == InviteResult(InviteStatus.SENT, "Ana")
    assert modal.typed == ["Olá, Ana!"]


# --------------------------------------------------------------------------
# The helpers, against a hand-built page
# --------------------------------------------------------------------------

def _button(text, enabled=True, **attrs):
    node = Node("button", [Node("span", text=text)], **attrs)
    node.is_enabled = lambda: enabled
    return node


def _dialog(*controls, screen="com.linkedin.sdui.flagshipnav.mynetwork.invitations.CustomInvite"):
    """The invite <dialog> as LinkedIn ships it: Dismiss sits outside the screen."""
    return Node("dialog", [
        _button("", aria_label="Dismiss", data_dialog_dismiss=""),
        Node("div", [Node("div", list(controls))], data_sdui_screen=screen),
    ], data_testid="dialog", open="")


def _modal_on(page):
    modal = SeleniumInviteModal(driver=page, guard=Guard(), pause=lambda low, high: None)
    return modal


def test_the_dialog_in_the_page_is_found_by_its_invite_screen():
    page = Node("body", [Node("dialog", [Node("p", text="Something else")], data_testid="dialog"),
                         _dialog(_button("Send without a note"))])
    screen = _modal_on(page).find_invite_modal(timeout=0)
    assert screen is not None and screen.get_attribute("data-sdui-screen").endswith("CustomInvite")


def test_no_invite_screen_means_no_modal():
    page = Node("body", [Node("dialog", [Node("p", text="Something else")], data_testid="dialog")])
    assert _modal_on(page).find_invite_modal(timeout=0) is None


def test_a_control_is_found_by_its_text_when_it_has_no_label():
    send = _button("Send without a note")
    page = Node("body", [_dialog(Node("a", [Node("span", text="Add a note")]), send)])
    assert _modal_on(page).find_control(modal_module.SEND_WITHOUT_NOTE, timeout=0) is send


def test_send_is_not_send_without_a_note():
    send = _button("Send")
    page = Node("body", [_dialog(_button("Cancel"), send,
                                 screen="com.linkedin.sdui.flagshipnav.mynetwork.invitations.CustomInviteCompose")])
    assert _modal_on(page).find_control(modal_module.SEND_NOTE, timeout=0) is send
    page = Node("body", [_dialog(_button("Send without a note"))])
    assert _modal_on(page).find_control(modal_module.SEND_NOTE, timeout=0) is None


def test_a_disabled_send_is_not_returned_when_enabled_is_required():
    page = Node("body", [_dialog(_button("Send", enabled=False))])
    assert _modal_on(page).find_control(
        modal_module.SEND_NOTE, timeout=0, require_enabled=True) is None


def test_controls_outside_the_invite_screen_are_ignored():
    """The search page has its own buttons, such as "Dismiss verification card"."""
    page = Node("body", [_button("Send without a note"), _dialog(_button("Add a note"))])
    assert _modal_on(page).find_control(modal_module.SEND_WITHOUT_NOTE, timeout=0) is None


def test_dismiss_closes_the_dialog_not_the_search_page_banner():
    banner = _button("", aria_label="Dismiss verification card")
    page = Node("body", [banner, _dialog(_button("Send without a note"))])
    modal = _modal_on(page)
    clicked = []
    modal._robust_click = lambda element, description="": clicked.append(element)
    modal.dismiss_open_modal()
    assert [c.get_attribute("aria-label") for c in clicked] == ["Dismiss"]


def test_the_modal_is_closed_once_the_invite_screen_is_gone():
    assert _modal_on(Node("body")).wait_modal_closed(timeout=0) is True
    assert _modal_on(Node("body", [_dialog()])).wait_modal_closed(timeout=0) is False


class _Editor:
    """The tiptap editor: a contenteditable <div> that records what was typed."""
    tag_name = "div"

    def __init__(self):
        self.events = []

    def click(self):
        self.events.append(("click",))

    def clear(self):
        self.events.append(("clear",))

    def send_keys(self, text):
        self.events.append(("keys", text))


class _Driver:
    def __init__(self, editor):
        self.editor = editor

    def execute_script(self, script, *args):
        assert "insertText" in script and args[0] is self.editor
        self.editor.events.append(("insert", args[1]))


def test_the_editor_gets_plain_text_as_keystrokes_and_is_not_cleared():
    editor = _Editor()
    SeleniumInviteModal(_Driver(editor), Guard(), pause=None).fill_message_box(editor, "Olá, Ana!\nAbraço")
    assert editor.events == [("click",), ("keys", "Olá, Ana!\nAbraço")]


def test_the_editor_gets_each_emoji_inserted_where_it_falls():
    """ChromeDriver cannot type characters outside the BMP."""
    editor = _Editor()
    SeleniumInviteModal(_Driver(editor), Guard(), pause=None).fill_message_box(
        editor, "Olá! 😊\nIA 🤖🚀 sempre")
    assert editor.events == [("click",), ("keys", "Olá! "), ("insert", "😊"),
                             ("keys", "\nIA "), ("insert", "🤖🚀"), ("keys", " sempre")]
