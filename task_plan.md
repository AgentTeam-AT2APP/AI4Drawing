# Task Plan: Build New logicflow Pipeline

## Goal
Create a new strong-logic pipeline under `Dev-Try-MVP/text2scienceflow/logicflow` based on `doc/prd.md`, with scaffolding, schemas, and a runnable CLI, plus document how it connects to existing pipelines and report test results.

## Current Phase
Phase 5

## Phases

### Phase 1: Requirements & Discovery
- [x] Read `prd.md` constraints (logic-first, SVG-first, order 1→3→2)
- [x] Inspect `logicflow/` directory status
- [x] Identify integration points with AutoFigure-Edit & ppt
- [x] Record findings in findings.md
- **Status:** complete

### Phase 2: Planning & Structure
- [x] Define pipeline steps and artifacts
- [x] Define file/folder structure in `logicflow/`
- [x] Define minimal schemas (logic_graph, layout_plan, run_manifest)
- **Status:** complete

### Phase 3: Implementation
- [x] Create scaffolding files and CLI
- [x] Implement minimal step runners (logic extract → draft → layout → svg/export stubs)
- [x] Wire outputs into a run directory
- **Status:** complete

### Phase 4: Testing & Verification
- [x] Run CLI on sample input
- [x] Verify expected files are generated
- [x] Capture test output in progress.md
- **Status:** complete

### Phase 5: Delivery
- [x] Summarize changes and usage
- [x] List next steps for full model integration
- **Status:** complete

## Decisions Made
| Decision | Rationale |
|----------|-----------|
| Order steps as logic_graph → draft image → layout_plan | Matches updated PRD (1→3→2) and user preference |
| Create scaffold with placeholders | Allows immediate pipeline wiring, model integration later |

## Errors Encountered
| Error | Resolution |
|-------|------------|
| session-catchup.py path not found under .claude | Use skill path under .codex/skills/planning-with-files/scripts |
