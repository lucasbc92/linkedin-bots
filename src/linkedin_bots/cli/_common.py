"""Helpers every command shares: log set-up and template resolution."""
import logging
import sys

from argcomplete.completers import BaseCompleter

from linkedin_bots.shared.infrastructure.logging_setup import setup_logging, week_log_path
from linkedin_bots.shared.infrastructure.paths import DataHomeError, log_dir
from linkedin_bots.shared.infrastructure.templates import (resolve_template, template_dir,
                                                           user_template_dir)

LOG_LEVELS = ["DEBUG", "INFO", "WARN", "ERROR"]


def add_log_level(parser):
    parser.add_argument(
        "-l", "--log-level", default="INFO", choices=LOG_LEVELS,
        help="Log verbosity (default: INFO)")


def add_port(parser):
    parser.add_argument(
        "--port", type=int, default=9222,
        help="DevTools port of the Chrome to attach to (default: 9222). Give "
             "each account its own Chrome and port to run them side by side")


def start_logging(context, level_name):
    """Log to this context's weekly file and the console.

    Returns ``(logger, log file path)``; the path is logged now and again
    when the run ends, since the file lives outside the repository.
    """
    level = (logging.WARNING if level_name == "WARN"
             else getattr(logging, level_name, logging.INFO))
    path = week_log_path(log_dir=log_dir(context))
    logger = setup_logging(level=level, log_file=path)
    logger.info(f"Log file: {path}")
    return logger, path


class TemplateCompleter(BaseCompleter):
    """Complete ``-m`` with one context's .txt templates, the user's own and the shipped ones."""

    def __init__(self, context):
        self._context = context

    def __call__(self, prefix, **kwargs):
        names = set()
        for folder in (user_template_dir, template_dir):
            try:
                names.update(p.name for p in folder(self._context).iterdir()
                             if p.suffix == ".txt" and p.name.startswith(prefix))
            except (OSError, DataHomeError):
                pass
        return sorted(names)


def require_template(value, context, flag, logger):
    """Resolve a ``-m``-style value and exit unless the file exists.

    MessageTemplates falls back to a generic "Hello {name}!" when a file is
    missing, so without this a typo in a filename sends that text to real
    contacts instead of stopping the run.
    """
    path = resolve_template(value, context)
    if not path.is_file():
        logger.error(f"Template '{path}' ({flag}) not found.")
        sys.exit(1)
    return path
