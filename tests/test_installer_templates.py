"""The messages the Windows installer writes into a new user's data folder.

They are sent to real people under that user's name, so they may only say what
is true of any developer. installer/<language>/ mirrors the data folder.
"""
from pathlib import Path

import pytest

from tests.test_shipped_templates import INVITE_LIMIT, NAME_ROOM, PERSONAL

INSTALLER = Path(__file__).resolve().parents[1] / "installer"
LANGUAGES = ("en", "pt-BR")
# Every template a command looks up on its own, with no -m given.
DEFAULTS = {
    "connecting/templates/message.txt",
    "connecting/templates/dev_message.txt",
    "messaging/templates/message.txt",
    "messaging/templates/dev_message.txt",
    "messaging/templates/generic_message.txt",
}
# True of the author, not of whoever runs the installer.
AUTHOR = (*PERSONAL, "Elo", "Luizalabs", "Vivo", "UFSC", "Java", "full stack", "Full Stack")


@pytest.mark.parametrize("language", LANGUAGES)
def test_each_language_installs_every_default_template(language):
    folder = INSTALLER / language
    assert {p.relative_to(folder).as_posix() for p in folder.rglob("*.txt")} == DEFAULTS


@pytest.mark.parametrize("language", LANGUAGES)
@pytest.mark.parametrize("template", sorted(DEFAULTS))
def test_an_installed_template_greets_by_name_and_fits_any_developer(language, template):
    text = (INSTALLER / language / template).read_text(encoding="utf-8")
    assert "{name}" in text
    for marker in AUTHOR:
        assert marker not in text


@pytest.mark.parametrize("language", LANGUAGES)
@pytest.mark.parametrize("template", sorted(t for t in DEFAULTS if t.startswith("connecting")))
def test_an_installed_invitation_leaves_room_for_long_names(language, template):
    text = (INSTALLER / language / template).read_text(encoding="utf-8").strip()
    units = len(text.replace("{name}", "").encode("utf-16-le")) // 2
    assert units + NAME_ROOM <= INVITE_LIMIT
