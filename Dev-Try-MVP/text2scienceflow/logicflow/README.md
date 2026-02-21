# logicflow

Strong-logic pipeline scaffold based on `doc/prd.md`.

## Goal
- Logic-first, SVG-first pipeline
- Order: logic_graph → draft image → layout_plan → svg/export
- Fully automatic with optional manual intervention points

## Artifacts
- `logic_graph.json`: nodes + relations extracted from text
- `figure.png`: draft figure (logic-constrained)
- `layout_plan.json`: layout derived from draft image
- `template.svg`: svg template from layout
- `final.svg`: svg with content
- `diagram.drawio` / `final.pptx`: derived formats (stub in scaffold)

## Manual Intervention Points
- `logic_graph.json`
- `layout_plan.json`
- `template.svg`

## CLI
```bash
python3 /Users/oujiazhan/Desktop/实验室/社团/代码/AI4Drawing/Dev-Try-MVP/text2scienceflow/logicflow/pipeline.py \
  --method_text /Users/oujiazhan/Desktop/实验室/社团/代码/AI4Drawing/Dev-Try-MVP/text2scienceflow/input/AutoFigure-Edit/paper.txt
```

Outputs go to `logicflow/outputs/run_<timestamp>/`.

### AutoFigure-Edit Integration (optional)
If you want a real draft image + SAM boxes, enable AutoFigure-Edit:
```bash
python3 /Users/oujiazhan/Desktop/实验室/社团/代码/AI4Drawing/Dev-Try-MVP/text2scienceflow/logicflow/pipeline.py \
  --method_text /Users/oujiazhan/Desktop/实验室/社团/代码/AI4Drawing/Dev-Try-MVP/text2scienceflow/input/AutoFigure-Edit/paper.txt \
  --use_autofigure \
  --autofigure_script /Users/oujiazhan/Desktop/实验室/社团/代码/AI4Drawing/Dev-Try-MVP/text2scienceflow/AutoFigure-Edit/autofigure2.py
```

### LLM Logic + Draft (required)
LLM-based logic extraction and draft generation are required. You can pass provider/api/model params, or rely on `UNIAPI_API_KEY` + `UNIAPI_API_URL` from your shell.
```bash
python3 /Users/oujiazhan/Desktop/实验室/社团/代码/AI4Drawing/Dev-Try-MVP/text2scienceflow/logicflow/pipeline.py \
  --method_text /Users/oujiazhan/Desktop/实验室/社团/代码/AI4Drawing/Dev-Try-MVP/text2scienceflow/input/AutoFigure-Edit/paper.txt \
  --autofigure_script /Users/oujiazhan/Desktop/实验室/社团/代码/AI4Drawing/Dev-Try-MVP/text2scienceflow/AutoFigure-Edit/autofigure2.py \
  --provider uniapi \
  --api_key $UNIAPI_KEY \
  --base_url $UNIAPI_BASE_URL
```
