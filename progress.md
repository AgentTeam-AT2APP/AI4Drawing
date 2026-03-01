# Progress Log

## 2026-02-26
- Implemented v2 schema/prompt and tests:
  - `extractors/schemas_v2.py`
  - `extractors/prompts_v2.py`
  - `tests/test_schemas_v2.py`
  - `tests/test_prompts_v2.py`
  - `tests/conftest.py`
- Unit tests executed:
  - `pytest tests/test_schemas_v2.py tests/test_prompts_v2.py -v`
  - Result: 14 passed
- Implemented v2 style processing and tests:
  - `style/style_dimensions.py`
  - `style/style_processor.py`
  - `tests/test_style_processor.py`
- Unit tests executed:
  - `pytest tests/test_style_processor.py -v`
  - Result: 5 passed
- Implemented v2 prompt builder and tests:
  - `prompt_builder_v2.py`
  - `tests/test_prompt_builder_v2.py`
- Unit tests executed:
  - `pytest tests/test_prompt_builder_v2.py -v`
  - Result: 4 passed
- Implemented v2 extractor and pipeline scaffolding:
  - `extractors/structured_extractor_v2.py`
  - `tests/test_extractor_v2.py` (API-gated)
  - `pipeline_v2.py`
  - `cli_v2.py`
- Set v2 default output path to `outputs_v2`.
- Replaced default `cli.py` to run v2 pipeline and added `--style-desc`.
- Updated README to reflect v2 default CLI and mark v1 legacy.
- API-gated tests not run (requires UNIAPI_API_KEY/UNIAPI_API_URL).

## 2026-02-27
- Fixed v2 extraction to normalize/drop invalid connections before schema validation.
- End-to-end run succeeded with ClearAgent PDF:
  - outputs: `outputs_v2/roadmap_structure.json`, `outputs_v2/style_description.txt`,
    `outputs_v2/generation_prompt.txt`, `outputs_v2/generated_diagram.png`.
- Added preset style `engineering_report` and made it default in v2.
- Updated CLI defaults and README; tests for style processor updated.
- Unit tests executed:
  - `pytest tests/test_style_processor.py -v`
  - Result: 7 passed
- Added integration tests: `tests/test_integration_v2.py` (API-gated).
- Implemented plan-required additions in original files:
  - `schemas.py` (FlexibleRoadmap/Connection)
  - `prompts.py` (build_flexible_prompt)
  - `structured_extractor.py` (extract_flexible)
  - `prompt_builder.py` (FlexiblePromptBuilder)
  - added tests: `test_flexible_roadmap.py`, `test_flexible_prompt.py`, `test_flexible_prompt_builder.py`, `test_end_to_end_v2.py`
  - added `validate_v2.sh`
- End-to-end test passed after fix:
  - `pytest tests/test_end_to_end_v2.py -v -s` => PASSED
