"""Command-line entry point.

Subcommands get wired up in later phases (parser, optimizer, render).
"""

import sys


def main() -> int:
    sys.stderr.write(
        "hoi4-templates: scaffold only. No subcommands implemented yet.\n"
        "See README.md for project status.\n"
    )
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
