"""linkedin-bots connect — send connection requests from people-search results."""
import argparse
import sys

from linkedin_bots.cli._common import (TemplateCompleter, add_log_level, add_port,
                                       require_template, start_logging)
from linkedin_bots.connecting.adapters.last_search_file import LastSearchFile
from linkedin_bots.connecting.domain.audiences import JAVA_DEVS, TECH_RECRUITERS
from linkedin_bots.connecting.domain.tech_recruiter import DEFAULT_MIN_SCORE
from linkedin_bots.shared.infrastructure.templates import resolve_template

EPILOG = """
examples:
  linkedin-bots connect
  linkedin-bots connect -m message_english.txt
  linkedin-bots connect -n                         # no note
  linkedin-bots connect -y -l INFO                 # auto-continue, less verbose
  linkedin-bots connect -r                         # navigate in reverse (Previous)
  linkedin-bots connect --resume                   # reopen the page the last run stopped on
  linkedin-bots connect --max 80                   # stop once 80 were sent this week
  linkedin-bots connect --current                  # how many were sent this week
  linkedin-bots connect --any-title                # invite every recruiter, not just tech
  linkedin-bots connect --title-score 0.9          # stricter tech-recruiter filter
  linkedin-bots connect -f                         # fast: minimal pauses between invites
  linkedin-bots connect --java-devs                # senior Java devs, dev_message.txt
  linkedin-bots connect --java-devs -m dev_message_english.txt

by default only headlines that read as a *tech* recruiter are invited
(scored by linkedin_bots/connecting/domain/tech_recruiter.py); with --java-devs,
only experienced Java developers (linkedin_bots/connecting/domain/java_dev.py)
and the default template is dev_message.txt; templates: your
own in <data home>/connecting/templates/ win over the shipped ones in
src/linkedin_bots/connecting/templates/
"""


def add_parser(sub):
    cp = sub.add_parser(
        "connect",
        help="Send connection requests with personalized notes",
        description="Walk LinkedIn people-search results and send "
                    "personalised connection invitations.",
        epilog=EPILOG,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    cp.add_argument(
        "-y", "--yes", action="store_true",
        help="Auto-continue past the weekly close-to-limit warning")
    m_connect = cp.add_argument(
        "-m", "--message", metavar="FILE",
        help="Template file in the connecting templates  (default: message.txt, "
             "or dev_message.txt with --java-devs)")
    m_connect.completer = TemplateCompleter("connecting")
    cp.add_argument(
        "-r", "--reverse", action="store_true",
        help="Navigate in reverse order (click Previous instead of Next)")
    cp.add_argument(
        "--resume", action="store_true",
        help="Open the last run's search in a new tab, on the page it stopped "
             "on, and continue from there")
    cp.add_argument(
        "-n", "--no-message", action="store_true",
        help="Send invitations without an accompanying note")
    cp.add_argument(
        "--max", dest="max_invites", type=int, metavar="N",
        help="Stop once N invitations have been sent this week, earlier runs "
             "included (blast-radius limit)")
    cp.add_argument(
        "--current", action="store_true",
        help="Print how many invitations were sent this week and exit")
    cp.add_argument(
        "--java-devs", action="store_true",
        help="Invite experienced (senior/specialist) Java developers instead of "
             "tech recruiters")
    cp.add_argument(
        "--any-title", action="store_true",
        help="Invite everyone in the results, skipping the headline filter")
    cp.add_argument(
        "--title-score", type=float, default=DEFAULT_MIN_SCORE, metavar="S",
        help=f"Minimum headline similarity score, 0.0-1.0 "
             f"(default: {DEFAULT_MIN_SCORE})")
    cp.add_argument(
        "-f", "--fast", action="store_true",
        help="Shrink the randomized pauses between invitations and pages to a "
             "minimum (faster, but a more obviously automated pattern)")
    add_log_level(cp)
    add_port(cp)
    cp.set_defaults(run=run)


def run(args):
    if args.current:
        from linkedin_bots.connecting.adapters.invite_ledger_jsonl import (
            count_invites_for_week)
        from linkedin_bots.shared.domain.weeks import current_week_start
        print(f"Invitations sent this week (week of {current_week_start()}): "
              f"{count_invites_for_week()}")
        return

    logger, log_path = start_logging("connecting", args.log_level)

    audience = JAVA_DEVS if args.java_devs else TECH_RECRUITERS
    message = args.message or ("dev_message.txt" if args.java_devs else "message.txt")
    message_file = resolve_template(message, "connecting")
    if not args.no_message:
        message_file = require_template(message, "connecting",
                                        "-m/--message", logger)

    last_search = LastSearchFile()
    last_link = last_search.load()
    if args.resume and not last_link:
        logger.error("Nothing to resume: no search has been saved yet. Open the "
                     "search in Chrome and run without --resume.")
        sys.exit(1)

    logger.info("=" * 60)
    logger.info("LinkedIn Connect Bot")
    logger.info(f"  Mode       : {'no note (-n)' if args.no_message else 'personalized note'}")
    if not args.no_message:
        logger.info(f"  Message    : {message_file}")
    logger.info(f"  Navigation : {'reverse (Previous)' if args.reverse else 'forward (Next)'}")
    if last_link:
        logger.info(f"  Last search: {last_link}"
                    f"{'' if args.resume else ' (--resume continues there)'}")
    logger.info(f"  Auto-cont  : {'on (-y)' if args.yes else 'off'}")
    logger.info(f"  Max invites: {f'{args.max_invites} this week' if args.max_invites else 'unlimited'}")
    logger.info(f"  Titles     : {'anyone (--any-title)' if args.any_title else f'{audience.label}s only (score >= {args.title_score:.2f})'}")
    logger.info(f"  Pacing     : {'fast (-f)' if args.fast else 'humanized'}")
    logger.info(f"  Log level  : {args.log_level}")
    logger.info("=" * 60)

    # Imported here, not at module scope: they pull in Selenium.
    from linkedin_bots.connecting.adapters.invite_ledger_jsonl import JsonlInviteLedger
    from linkedin_bots.connecting.adapters.selenium.invite_modal import SeleniumInviteModal
    from linkedin_bots.connecting.adapters.selenium.limit_guard import SeleniumLimitGuard
    from linkedin_bots.connecting.adapters.selenium.profile_page import SeleniumProfilePage
    from linkedin_bots.connecting.adapters.selenium.search_results_page import (
        SeleniumSearchResults)
    from linkedin_bots.connecting.application.send_invitations import (InviteSettings,
                                                                       SendInvitations)
    from linkedin_bots.shared.infrastructure.browser import create_driver
    from linkedin_bots.shared.infrastructure.console import ask_yes_no
    from linkedin_bots.shared.infrastructure.pacing import HumanPause
    from linkedin_bots.shared.infrastructure.sleep import allow_sleep, prevent_sleep
    from linkedin_bots.shared.infrastructure.template_files import load_templates

    driver, perf_logging = create_driver(attach_to_existing=True, port=args.port)
    templates = None if args.no_message else load_templates(str(message_file), max_length=300)
    pause = HumanPause(fast=args.fast)
    guard = SeleniumLimitGuard(driver, perf_logging, ask_yes_no, auto_continue=args.yes)
    use_case = SendInvitations(
        SeleniumSearchResults(driver, guard, pause, reverse=args.reverse),
        SeleniumProfilePage(driver, pause),
        SeleniumInviteModal(driver, guard, pause),
        guard, JsonlInviteLedger(), last_search, pause, templates,
        InviteSettings(no_message=args.no_message, max_invites=args.max_invites,
                       tech_only=not args.any_title, min_title_score=args.title_score,
                       reverse=args.reverse, audience=audience))
    prevent_sleep()
    try:
        use_case.run(max_pages=100, resume_link=last_link if args.resume else None)
    except KeyboardInterrupt:
        logger.warning("Stopped by user (Ctrl+C)")
    except Exception as e:
        logger.error(f"Stopped due to error: {e}")
    finally:
        allow_sleep()
        logger.info(f"Log file: {log_path}")
