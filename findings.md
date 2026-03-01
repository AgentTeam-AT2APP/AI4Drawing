# Findings

## Current Code State (v1)
- `extractors/schemas.py` enforces three-column structure with fixed fields.
- `extractors/prompts.py` forces three-column layout in prompt rules.

## v2 Phase 1 Implemented
- `extractors/schemas_v2.py` added with flexible `data` and connection validation.
- `extractors/prompts_v2.py` added with multi-structure few-shot examples.
- Tests added: `tests/test_schemas_v2.py`, `tests/test_prompts_v2.py`.
- `tests/conftest.py` ensures local import path for pytest.

## v2 Phase 2 Implemented
- `style/style_dimensions.py` defines 9 style dimensions.
- `style/style_processor.py` supports user style parsing + presets.
- Tests added: `tests/test_style_processor.py`.

## v2 Phase 3 Implemented
- `prompt_builder_v2.py` builds 4-layer prompts for multiple structure types.
- Tests added: `tests/test_prompt_builder_v2.py`.

## v2 Phase 4 Implemented
- `extractors/structured_extractor_v2.py` added (LLM extraction using v2 prompt/schema).
- `tests/test_extractor_v2.py` added (API-gated).
- `pipeline_v2.py` added (5-step pipeline).
- `cli_v2.py` added (v2 CLI entry).

## Style Reference (style.md)
- 9 dimensions: visual medium/texture, color scheme, typography, shape language, lines/connection, icon/illustration, information structure, whitespace/grid, tone/scene tag.

## Validation Sample
- PDF for validation: `Dev-Try-MVP/text2scienceflow/input/ClearAgent：AgenticBinaryAnalysisforEffective.pdf`.
