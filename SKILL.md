---
name: "krpc-python-docs"
description: "Use when the user asks for kRPC or Kerbal Space Program Python API help, wants grounded examples from the current kRPC Python docs, needs method or property signatures, or needs to verify an API call before writing code. Query the live kRPC Python docs with the bundled scripts before answering."
---

# kRPC Python Docs

Use this skill to answer kRPC Python API questions by querying the live kRPC Python documentation.

## Quick start

- Use `python3 scripts/query_live_docs.py search "<query>" --limit 5` for broad lookup.
- Use `python3 scripts/fetch_doc_page.py "<slug-or-url>"` when the page is known.
- Use `python3 scripts/get_api_member.py SpaceCenter Vessel orbit` for a member lookup.
- Read only the material needed to answer the question.

## Workflow

1. Identify whether the user needs a broad search, a page fetch, or a member lookup.
2. Query the live docs before writing kRPC code from memory.
3. Fetch the most relevant page or member details.
4. Answer from the fetched content, not from guesswork.
5. State clearly when the live docs do not confirm the requested API.

## Reference map

- `references/overview.md`: skill scope, live docs root, and script inventory.
- `references/query-patterns.md`: example searches and lookup strategies.
- `references/limitations.md`: network and parsing caveats.

## Quality rules

- Prefer live doc evidence over memory.
- Do not invent kRPC APIs.
- If a lookup fails, report what was searched and why the result is inconclusive.
