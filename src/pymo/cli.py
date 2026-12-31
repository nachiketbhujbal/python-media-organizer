"""Unified ``pymo`` command-line entry point."""

from __future__ import annotations

import argparse
import logging
import time
from collections.abc import Callable, Sequence
from pathlib import Path

from pymo import (
    __version__,
    analyze,
    correct_extensions,
    migrate,
    organize,
    policy,
    quarantine,
    queue,
    rename,
    scan,
    validate,
    verify_migration,
)
from pymo.cache import cli as cache_cli
from pymo.config import add_show_ignored_argument
from pymo.duplicates import images, videos
from pymo.logging_config import (
    LoggingConfigurationError,
    configure_logging,
    log_level_choices,
)
from pymo.migration.private_io import parse_private_io
from pymo.progress import format_duration


def _commands() -> dict[str, Callable[[Sequence[str] | None], int]]:
    """Build the small dispatch table without mutable module-level state."""
    return {
        "scan": scan.main,
        "analyze": analyze.main,
        "cache": cache_cli.main,
        "validate": validate.main,
        "verify-migration": verify_migration.main,
        "correct-extensions": correct_extensions.main,
        "migrate": migrate.main,
        "policy": policy.main,
        "queue": queue.main,
        "quarantine-dups": quarantine.main,
        "organize": organize.main,
        "rename": rename.main,
        "find-image-duplicates": images.main,
        "find-video-duplicates": videos.main,
    }


def _visibility_profile_choices() -> tuple[str, ...]:
    return ("full", "private", "quiet")


def _profile_console_level(profile: str | None) -> str | None:
    if profile == "full":
        return "DEBUG"
    if profile == "private":
        return "INFO"
    if profile == "quiet":
        return "WARNING"
    return None


def _supports_show_files(command: str, cache_action: str | None) -> bool:
    return command in {"validate", "verify-migration", "migrate"} or (
        command == "cache" and cache_action in {"warm", "refresh"}
    )


def _supports_show_ignored(command: str, cache_action: str | None) -> bool:
    return command not in {
        "analyze",
        "cache",
        "quarantine-dups",
        "policy",
        "queue",
    } or (command == "cache" and cache_action in {"warm", "refresh"})


def _contains_option(arguments: Sequence[str], options: set[str]) -> bool:
    return any(value.partition("=")[0] in options for value in arguments)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pymo",
        description="Safe, local-first tools for organizing media collections.",
    )
    parser.add_argument(
        "--migration-private-binding", type=parse_private_io, help=argparse.SUPPRESS
    )
    parser.add_argument("--version", action="version", version=f"pymo {__version__}")
    output = parser.add_mutually_exclusive_group()
    output.add_argument(
        "--verbose", action="store_true", help="show diagnostic logging"
    )
    output.add_argument(
        "--quiet", action="store_true", help="show only warnings and errors"
    )
    output.add_argument(
        "--console-log-level",
        type=str.upper,
        choices=log_level_choices(),
        help="minimum conventional level for human-readable console logging",
    )
    output.add_argument(
        "--visibility",
        type=str.lower,
        choices=_visibility_profile_choices(),
        metavar="{full,private,quiet}",
        help=(
            "select a coherent console and path-disclosure profile; "
            "the default remains private"
        ),
    )
    parser.add_argument(
        "--log-file",
        type=Path,
        help="also write detailed logs to this explicit local path",
    )
    parser.add_argument(
        "--file-log-level",
        type=str.upper,
        choices=log_level_choices(),
        help=(
            "minimum conventional level for an explicit diagnostic log or "
            "migration stage logs"
        ),
    )
    timestamp_output = parser.add_mutually_exclusive_group()
    timestamp_output.add_argument(
        "--timestamps",
        dest="timestamps",
        action="store_true",
        help=(
            "prefix each human-readable console line with an ISO timestamp " "(default)"
        ),
    )
    timestamp_output.add_argument(
        "--no-timestamps",
        dest="timestamps",
        action="store_false",
        help="omit timestamps from human-readable console output",
    )
    parser.set_defaults(timestamps=None)
    parser.add_argument(
        "--config",
        type=Path,
        help="use an alternate TOML configuration for this command",
    )
    add_show_ignored_argument(parser)
    parser.add_argument("command", choices=tuple(_commands()))
    parser.add_argument("arguments", nargs=argparse.REMAINDER)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    cache_action = (
        args.arguments[0] if args.command == "cache" and args.arguments else None
    )
    child_help = _contains_option(args.arguments, {"-h", "--help"})
    explicit_child_disclosure = _contains_option(
        args.arguments, {"--show-files", "--show-ignored"}
    )
    if args.visibility is not None and (args.show_ignored or explicit_child_disclosure):
        parser.error(
            "--visibility cannot be combined with --show-files or --show-ignored"
        )
    explicit_child_console = _contains_option(
        args.arguments, {"--verbose", "--quiet", "--console-log-level"}
    )
    if args.visibility is not None and explicit_child_console:
        parser.error(
            "--visibility cannot be combined with --verbose, --quiet, or "
            "--console-log-level"
        )
    if (
        args.command == "cache"
        and cache_action == "status"
        and args.visibility == "full"
        and not child_help
    ):
        parser.error("--visibility full is not used by cache status")
    if (
        args.command in {"find-image-duplicates", "find-video-duplicates"}
        and args.visibility == "full"
        and _contains_option(args.arguments, {"--summary"})
    ):
        parser.error("--visibility full cannot be combined with --summary")
    if args.command == "migrate" and args.log_file is not None:
        parser.error("migrate uses --log-dir for explicit per-stage private logs")
    if (
        args.file_log_level is not None
        and args.log_file is None
        and args.command != "migrate"
    ):
        parser.error("--file-log-level requires --log-file")
    if args.command == "analyze" and (args.log_file is not None or args.show_ignored):
        parser.error("analyze is aggregate only and does not write logs")
    if args.command == "policy" and (
        args.log_file is not None or args.config is not None or args.show_ignored
    ):
        parser.error(
            "policy owns explicit private artifacts; use policy plan --config for configuration"
        )
    if args.command == "queue" and (
        args.log_file is not None or args.config is not None or args.show_ignored
    ):
        parser.error(
            "queue uses only manifest-bound options; global persistent logs are unsupported"
        )
    started_at = time.monotonic()
    structured_json = (
        args.command
        in {
            "analyze",
            "scan",
            "validate",
            "cache",
            "verify-migration",
            "migrate",
            "queue",
        }
        and "--json" in args.arguments
    )
    if args.command == "migrate" and structured_json and args.visibility == "full":
        parser.error("--visibility full cannot be combined with migrate --json")
    profile_console_level = _profile_console_level(args.visibility)
    show_full_details = args.visibility == "full"
    suppress_human_logging = structured_json or child_help
    try:
        configure_logging(
            verbose=args.verbose and not suppress_human_logging,
            quiet=args.quiet and not suppress_human_logging,
            log_file=args.log_file,
            timestamps=args.timestamps is not False and not suppress_human_logging,
            console_level=(
                "INFO"
                if suppress_human_logging
                else profile_console_level or args.console_log_level
            ),
            file_level=args.file_log_level if args.log_file is not None else None,
            private_io=args.migration_private_binding,
        )
    except LoggingConfigurationError as error:
        parser.error(str(error))
    if not suppress_human_logging:
        logging.getLogger("pymo").debug("Dispatching pymo command: %s", args.command)
    commands = _commands()
    command_arguments = list(args.arguments)
    if (
        args.command == "cache"
        and cache_action == "status"
        and (args.config is not None or args.show_ignored)
    ):
        parser.error("--config and --show-ignored are not used by cache status")
    if args.command == "quarantine-dups" and (
        args.config is not None or args.show_ignored
    ):
        parser.error("--config and --show-ignored are not used by quarantine-dups")
    forwarded_options: list[str] = []
    if args.migration_private_binding is not None:
        if args.log_file is None:
            parser.error("private migration binding requires an explicit stage log")
        forwarded_options.extend(
            (
                "--migration-private-binding",
                args.migration_private_binding.as_argument(),
            )
        )
    if (args.show_ignored or show_full_details) and _supports_show_ignored(
        args.command, cache_action
    ):
        forwarded_options.append("--show-ignored")
    if show_full_details and _supports_show_files(args.command, cache_action):
        forwarded_options.append("--show-files")
    if args.config is not None:
        forwarded_options.extend(("--config", str(args.config)))
    if args.command == "migrate" and not structured_json:
        if args.verbose:
            forwarded_options.append("--verbose")
        elif args.quiet:
            forwarded_options.append("--quiet")
        elif profile_console_level is not None:
            forwarded_options.extend(("--console-log-level", profile_console_level))
        elif args.console_log_level is not None:
            forwarded_options.extend(("--console-log-level", args.console_log_level))
        if args.file_log_level is not None:
            forwarded_options.extend(("--file-log-level", args.file_log_level))
        if args.timestamps is not None:
            forwarded_options.append(
                "--timestamps" if args.timestamps else "--no-timestamps"
            )
    insertion = (
        1 if args.command == "cache" and cache_action in {"warm", "refresh"} else 0
    )
    command_arguments[insertion:insertion] = forwarded_options
    return_code: int | None = None
    interrupted = False
    parser_exit = False
    try:
        return_code = commands[args.command](command_arguments)
        return return_code
    except SystemExit:
        parser_exit = True
        raise
    except KeyboardInterrupt:
        interrupted = True
        return_code = 130
        if not structured_json:
            logging.getLogger("pymo").error("Interrupted by user.")
        return return_code
    finally:
        if not structured_json and not parser_exit:
            outcome = (
                "Interrupted"
                if interrupted
                else "Completed" if return_code is not None else "Stopped"
            )
            logging.getLogger("pymo").info(
                "%s %s in %s%s.",
                outcome,
                args.command,
                format_duration(time.monotonic() - started_at),
                f" (exit {return_code})" if return_code is not None else "",
            )
