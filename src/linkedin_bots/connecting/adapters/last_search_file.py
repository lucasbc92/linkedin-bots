"""The link of the last results page walked, so ``connect --resume`` can reopen it.

The whole link rather than a page number: it carries the search and its
filters too. Overwritten on every page, so a Ctrl+C never loses the place.
"""
import logging

from linkedin_bots.shared.infrastructure import paths

logger = logging.getLogger("linkedin_bot")


class LastSearchFile:
    def __init__(self, path=None):
        self.path = path or paths.context_dir("connecting") / "last_search.txt"

    def save(self, link):
        """Remember ``link`` as the place to resume from. Never raises."""
        try:
            self.path.write_text(link, encoding="utf-8")
        except OSError as e:
            logger.warning(f"Could not save the last search in {self.path}: {e}")

    def load(self):
        """The saved link, or None when no run has saved one."""
        try:
            return self.path.read_text(encoding="utf-8").strip() or None
        except FileNotFoundError:
            return None
