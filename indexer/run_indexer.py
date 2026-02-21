from __future__ import annotations

import argparse
import os

from indexer.pr_indexer import backfill_merged_prs


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Backfill merged pull requests into vector index.")
    parser.add_argument("--repo", default=os.getenv("REPO_NAME"), help="GitHub repo in owner/name format")
    parser.add_argument("--limit", type=int, default=50, help="Maximum merged PRs to index")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if not args.repo:
        raise SystemExit("--repo or REPO_NAME is required.")
    indexed = backfill_merged_prs(repo_name=args.repo, limit=args.limit)
    print(f"Indexed {len(indexed)} PRs.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

