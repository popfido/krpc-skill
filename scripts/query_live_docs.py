#!/usr/bin/env python3
from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass
from typing import Callable, cast

import requests

from common import build_snippet, crawl_live_docs


@dataclass(frozen=True)
class SearchResult:
    score: int
    title: str
    slug: str
    url: str
    snippet: str


def clamp_limit(limit: int) -> int:
    return max(1, min(limit, 20))


def search_docs(query: str, limit: int) -> list[SearchResult]:
    stripped_query = query.strip()
    if not stripped_query:
        return []

    lowered_query = stripped_query.lower()
    query_terms = [term for term in lowered_query.split() if term]
    results: list[SearchResult] = []
    session = requests.Session()
    crawled_count = 0

    for crawled in crawl_live_docs(session):
        crawled_count += 1
        page = crawled.page
        score = 0
        title_lower = page.title.lower()
        slug_lower = page.slug.lower()
        text_lower = page.text.lower()

        if lowered_query in title_lower:
            score += 8
        if lowered_query in slug_lower:
            score += 6
        if lowered_query in text_lower:
            score += 2

        title_term_matches = sum(1 for term in query_terms if term in title_lower)
        slug_term_matches = sum(1 for term in query_terms if term in slug_lower)
        text_term_matches = sum(1 for term in query_terms if term in text_lower)

        score += title_term_matches * 3
        score += slug_term_matches * 2
        score += text_term_matches

        if score == 0:
            continue

        snippet_query = stripped_query
        if lowered_query not in text_lower:
            for term in query_terms:
                if term in text_lower:
                    snippet_query = term
                    break

        results.append(
            SearchResult(
                score=score,
                title=page.title,
                slug=page.slug,
                url=page.url,
                snippet=build_snippet(page.text, snippet_query),
            )
        )

    if crawled_count == 0:
        raise SystemExit("Unable to reach the live kRPC docs site.")

    return sorted(results, key=lambda item: (-item.score, item.slug))[: clamp_limit(limit)]


def run_search(args: argparse.Namespace) -> int:
    limit = clamp_limit(args.limit)
    results = search_docs(args.query, limit)
    for result in results:
        print(
            "\t".join(
                [
                    str(result.score),
                    result.title,
                    result.slug,
                    result.url,
                    result.snippet,
                ]
            )
        )
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Search the live kRPC Python docs by crawling the official docs site."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    search_parser = subparsers.add_parser("search", help="Search the live docs")
    search_parser.add_argument("query", help="Search query")
    search_parser.add_argument("--limit", type=int, default=5, help="Maximum number of results")
    search_parser.set_defaults(func=run_search)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    runner = cast(Callable[[argparse.Namespace], int], args.func)
    return runner(args)


if __name__ == "__main__":
    sys.exit(main())
