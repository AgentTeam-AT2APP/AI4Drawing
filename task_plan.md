# Task Plan: Implement RoadmapGenerator v2.0 (Phases 1-5)

## Goal
Continue executing `Dev-Try-MVP/text2scienceflow/roadmap_generator/doc/PLAN.md`: finish Step 2 (schema/prompt), Step 3 (StyleProcessor), Step 4 (PromptBuilder), and complete integration tests.

## Current Phase
Phase 5

## Phases

### Phase 1: Step 2 Refactor (Schema + Prompt)
- [x] Add `extractors/schemas.py` FlexibleRoadmap/Connection
- [x] Add `extractors/prompts.py` build_flexible_prompt()
- [x] Add `extractors/structured_extractor.py` extract_flexible()
- [x] Add tests: `tests/test_flexible_roadmap.py`, `tests/test_flexible_prompt.py`
- [x] Run unit tests for flexible schema/prompt
- **Status:** complete

### Phase 2: Step 3 Style Processing
- [x] Ensure `style/style_dimensions.py` with 9 dimensions
- [x] Ensure `style/style_processor.py` supports preset + user style
- [x] Add/Update tests: `tests/test_style_processor.py`
- [x] Run unit tests for style processor
- **Status:** complete

### Phase 3: Step 4 Prompt Builder
- [x] Add `FlexiblePromptBuilder` to `prompt_builder.py`
- [x] Add tests: `tests/test_flexible_prompt_builder.py`
- [x] Run unit tests for flexible prompt builder
- **Status:** complete

### Phase 4: Integration Prep
- [x] Add `tests/test_end_to_end_v2.py` (API-gated)
- [x] Add `validate_v2.sh`
- **Status:** complete

### Phase 5: Integration Tests
- [x] Run end-to-end test (API)
- **Status:** complete

## Decisions Made
| Decision | Rationale |
|----------|-----------|
| Keep old logic intact; add new flexible logic | Preserve backward compatibility |
| Default style preset `engineering_report` | Use screenshot style as default template |
| API env variables: UNIAPI_API_KEY/UNIAPI_API_URL | Align with current stack |

## Errors Encountered
| Error | Attempt | Resolution |
|-------|---------|------------|
| ModuleNotFoundError: No module named 'extractors' in pytest | 1 | Added `tests/conftest.py` |
| RoadmapStructure validation error: missing to_node | 1 | Normalize/drop invalid connections before schema validation |
| TypeError: StyleProcessor.process_style missing user_description | 1 | Added default None to parameter |

## Notes
- Validation PDF: `Dev-Try-MVP/text2scienceflow/input/ClearAgent：AgenticBinaryAnalysisforEffective.pdf`
