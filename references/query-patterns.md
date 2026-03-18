# Query Patterns

Use these patterns when the user asks about kRPC Python APIs.

## Broad concept search

Use search when the user names a gameplay concept, a telemetry concept, or only part of an API name.

Examples:

- `python3 scripts/query_live_docs.py search "vessel flight telemetry" --limit 5`
- `python3 scripts/query_live_docs.py search "g force dynamic pressure" --limit 5`
- `python3 scripts/query_live_docs.py search "reference frame orbit" --limit 5`

## Page fetch

Use page fetch when the relevant page slug or URL is already known.

Examples:

- `python3 scripts/fetch_doc_page.py "python/api/space-center/vessel.html"`
- `python3 scripts/fetch_doc_page.py "https://krpc.github.io/krpc/python/api/space-center/flight.html"`

## Member lookup

Use member lookup when the user asks about a specific property or method.

Examples:

- `python3 scripts/get_api_member.py SpaceCenter Vessel orbit`
- `python3 scripts/get_api_member.py SpaceCenter Flight g_force`
- `python3 scripts/get_api_member.py SpaceCenter Vessel flight`

## Disambiguation

Some terms are broad. Prefer starting with search when the user only gives:

- `flight`
- `control`
- `orbit`
- `body`
- `reference frame`

After search, fetch the most relevant page or run a member lookup with the most likely class.
