"""
CLI entry point for oc-stats.
"""

import argparse
import sys
from .analyzer import compute_cli_stats
from .formatter import print_summary, print_detail
from .db import list_projects, get_db_path


def main():
    parser = argparse.ArgumentParser(
        prog="oc-stats",
        description="OpenCode session statistics — multi-provider cost analyzer",
    )
    parser.add_argument("--all", action="store_true", help="Aggregate all projects")
    parser.add_argument("--provider", metavar="NAME", help="Filter by provider (e.g. openai)")
    parser.add_argument("--model", metavar="NAME", help="Filter by model (e.g. gpt-5.2)")
    parser.add_argument("--since", metavar="TIME",
                        help="Time filter: 3d, 2w, 1h, or a date (2026-03-01)")
    parser.add_argument("--agent", choices=["main", "sub"],
                        help="Filter by agent type: main or sub")
    parser.add_argument("--detail", action="store_true", help="Show detailed breakdown")
    parser.add_argument("--list", action="store_true", help="List all known projects")

    args = parser.parse_args()

    # Check DB exists
    db = get_db_path()
    if not db.exists():
        print(f"Error: OpenCode database not found at {db}", file=sys.stderr)
        print("Make sure OpenCode is installed and has been run at least once.", file=sys.stderr)
        sys.exit(1)

    if args.list:
        projects = list_projects()
        if not projects:
            print("No projects found.")
            return
        print(f"Found {len(projects)} project(s):\n")
        for p in projects:
            print(f"  {p}")
        return

    project = None if args.all else None  # TODO: add per-project path arg if needed

    stats = compute_cli_stats(
        project=project,
        since=args.since,
        agent_filter=args.agent,
        provider_filter=args.provider,
        model_filter=args.model,
    )

    print_summary(stats)

    if args.detail:
        print_detail(stats)


if __name__ == "__main__":
    main()
