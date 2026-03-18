# krpc-python-docs

`krpc-python-docs` is a Claude/Codex skill for querying the live Kerbal Space Program, a.k.a. [kRPC](https://krpc.github.io/krpc/) Python documentation.

It replaces the old MCP-server approach with:

- a root-level skill layout with [`SKILL.md`](/Users/Fido/workspace/krpc-skill/SKILL.md), [`scripts/`](/Users/Fido/workspace/krpc-skill/scripts), and [`references/`](/Users/Fido/workspace/krpc-skill/references)
- live-query helper scripts
- small curated reference files for lookup strategy and limitations

## Repository Layout

```text
.
├── SKILL.md
├── agents/openai.yaml
├── scripts/
│   ├── common.py
│   ├── query_live_docs.py
│   ├── fetch_doc_page.py
│   └── get_api_member.py
├── references/
│   ├── overview.md
│   ├── query-patterns.md
│   └── limitations.md
├── README.md
└── plan.md
```

## Runtime Dependencies

The live-query scripts require:

- Python 3
- `requests`
- `beautifulsoup4`

Example setup with `uv`:

```bash
UV_CACHE_DIR=.uv-cache uv venv .venv
UV_CACHE_DIR=.uv-cache uv pip install --python .venv/bin/python requests beautifulsoup4 mypy pyyaml types-requests
```

## Script Usage

Search the live docs:

```bash
./.venv/bin/python scripts/query_live_docs.py search "vessel flight telemetry" --limit 5
```

Fetch a page:

```bash
./.venv/bin/python scripts/fetch_doc_page.py "python/api/space-center/vessel.html"
```

Find a member:

```bash
./.venv/bin/python scripts/get_api_member.py SpaceCenter Vessel orbit
```

## Validation

Validate the scripts with strict type-checking:

```bash
./.venv/bin/python -m mypy --strict scripts
```

Validate the skill structure:

```bash
./.venv/bin/python /Users/Fido/.codex/skills/.system/skill-creator/scripts/quick_validate.py \
  /Users/Fido/workspace/krpc-skill
```

## Notes

- The skill does not depend on a custom MCP server.
- The skill queries the live kRPC docs at `https://krpc.github.io/krpc/python.html`.
- Network or upstream HTML failures are documented in [`limitations.md`](/Users/Fido/workspace/krpc-skill/references/limitations.md).
