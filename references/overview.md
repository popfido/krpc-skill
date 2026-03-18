# Overview

This skill helps Claude or Codex answer kRPC Python API questions by querying the live kRPC Python documentation at `https://krpc.github.io/krpc/python.html`.

Available runtime scripts:

- `scripts/query_live_docs.py`: crawl and search the live docs
- `scripts/fetch_doc_page.py`: fetch one docs page by slug or full URL
- `scripts/get_api_member.py`: locate a member by service, class, and member name

Dependency assumptions:

- Python 3
- `requests`
- `beautifulsoup4`

The skill does not ship a committed docs snapshot and does not depend on a custom MCP server.
