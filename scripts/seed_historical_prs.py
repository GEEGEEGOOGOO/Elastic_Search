from __future__ import annotations

import argparse
import os

from indexer.pr_indexer import backfill_merged_prs


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Seed historical merged PRs into Elasticsearch.")
    parser.add_argument("--repo", default=os.getenv("REPO_NAME"), help="GitHub repo in owner/name format")
    parser.add_argument("--limit", type=int, default=100, help="How many merged PRs to ingest")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if not args.repo:
        raise SystemExit("--repo or REPO_NAME is required")
    indexed = backfill_merged_prs(repo_name=args.repo, limit=args.limit)
    print(f"Seeded {len(indexed)} merged PRs.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

