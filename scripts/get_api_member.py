#!/usr/bin/env python3
from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass

import requests

from common import crawl_live_docs, extract_members, MemberEntry


@dataclass(frozen=True)
class ScoredMember:
    score: int
    entry: MemberEntry


def score_member(member_id: str, service: str, class_name: str, member: str) -> int:
    target = f"{service}.{class_name}.{member}".lower()
    normalized_member_id = member_id.lower()
    if normalized_member_id == target:
        return 100
    if target in normalized_member_id:
        return 80
    if member.lower() in normalized_member_id and class_name.lower() in normalized_member_id:
        return 50
    if member.lower() in normalized_member_id:
        return 20
    return 0


def find_members(service: str, class_name: str, member: str) -> list[ScoredMember]:
    session = requests.Session()
    candidates: list[ScoredMember] = []
    crawled_count = 0

    for crawled in crawl_live_docs(session):
        crawled_count += 1
        for entry in extract_members(crawled.page.url, crawled.page.title, crawled.soup):
            score = score_member(entry.member_id, service, class_name, member)
            if score == 0:
                continue
            candidates.append(ScoredMember(score=score, entry=entry))

    if crawled_count == 0:
        raise SystemExit("Unable to reach the live kRPC docs site.")

    return sorted(candidates, key=lambda item: (-item.score, item.entry.member_id))


def render_match(scored_member: ScoredMember, *, header: str) -> str:
    entry = scored_member.entry
    lines = [
        header,
        f"Score: {scored_member.score}",
        f"ID: {entry.member_id}",
        f"Title: {entry.title}",
        f"URL: {entry.url}",
        f"Signature: {entry.signature}",
        f"Description: {entry.description}",
    ]
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Find an API member in the live kRPC Python docs."
    )
    parser.add_argument("service", help="Service name, for example SpaceCenter")
    parser.add_argument("class_name", help="Class name, for example Vessel")
    parser.add_argument("member", help="Member name, for example orbit")
    parser.add_argument(
        "--alternatives",
        type=int,
        default=3,
        help="Number of alternative matches to print after the best match",
    )
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    matches = find_members(args.service, args.class_name, args.member)
    if not matches:
        raise SystemExit(
            f"No API member matched {args.service}.{args.class_name}.{args.member}"
        )

    print(render_match(matches[0], header="Best match"))
    alternative_limit = max(0, args.alternatives)
    if alternative_limit > 0:
        for index, scored_member in enumerate(matches[1 : 1 + alternative_limit], start=1):
            print()
            print(render_match(scored_member, header=f"Alternative {index}"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
