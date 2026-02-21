# Findings

## Repository Context
- Target directory for new pipeline: `Dev-Try-MVP/text2scienceflow/logicflow`
- PRD defines strong-logic pipeline with SVG-first output and order: logic_graph → draft image → layout_plan

## Existing Pipelines
- AutoFigure-Edit: text → figure.png → SAM boxes → template.svg → optimized_template.svg → final.svg
- ppt: layout/content extraction → PPT/draw.io

## Key Constraints from PRD
- Logic-first, template optional, style must not distort logic
- Layout derived from image after draft generation
- SVG is single source of truth for downstream formats
- Allow manual intervention at logic_graph/layout_plan/template.svg

## Integration Notes
- logicflow supports optional AutoFigure-Edit call via CLI flags
- When boxlib.json is available, layout_plan is derived from those boxes (preferred)

