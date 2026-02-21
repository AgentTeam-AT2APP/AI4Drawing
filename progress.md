# Progress Log

- Initialized planning files and captured PRD constraints.
- Created logicflow scaffolding: README, schemas, steps, CLI.
- Added optional AutoFigure-Edit integration.
- Upgraded logic_extract to LLM-only (no fallback).
- Upgraded draft_generate to LLM/AutoFigure-only (no placeholder fallback).
- Enforced layout_plan to require boxlib.json (no grid fallback).
- Connected export_formats to real drawio_exporter and ppt utils.

## Tests
1) LLM logic (gpt-5-mini via UNIAPI):
- Command: `pipeline.py ... --provider uniapi --stop_after 1`
- Result: APIConnectionError (SSL UNEXPECTED_EOF_WHILE_READING). Network/SSL issue.

