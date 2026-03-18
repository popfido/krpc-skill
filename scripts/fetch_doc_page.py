#!/usr/bin/env python3
from __future__ import annotations

import argparse
import sys

import requests

from common import allowed, extract_page_title, extract_text, fetch_soup, normalize_slug_or_url, slug_to_url


def fetch_page(slug_or_url: str) -> str:
    url = slug_to_url(slug_or_url)
    if not allowed(url):
        raise SystemExit(f"Unsupported docs URL: {slug_or_url}")

    session = requests.Session()
    try:
        soup = fetch_soup(session, url)
    except requests.RequestException as exc:
        raise SystemExit(f"Unable to fetch the live kRPC docs page: {url}") from exc
    slug = normalize_slug_or_url(slug_or_url)
    title = extract_page_title(soup, slug)
    text = extract_text(soup)
    return "\n".join(
        [
            f"# {title}",
            "",
            f"- URL: {url}",
            f"- Slug: {slug}",
            "",
            text,
        ]
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Fetch a live kRPC Python docs page by slug or URL."
    )
    parser.add_argument("slug_or_url", help="Docs slug or full docs URL")
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    print(fetch_page(args.slug_or_url))
    return 0


if __name__ == "__main__":
    sys.exit(main())
