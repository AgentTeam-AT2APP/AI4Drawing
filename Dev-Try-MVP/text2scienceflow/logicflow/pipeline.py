from __future__ import annotations

import argparse
import importlib.util
import json
import os
from datetime import datetime
from pathlib import Path

from steps.logic_extract import extract_logic_graph
from steps.draft_generate import generate_draft_figure
from steps.layout_from_image import build_layout_plan
from steps.svg_generate import generate_svg
from steps.export_formats import export_drawio, export_ppt


BASE_DIR = Path(__file__).resolve().parent
OUTPUTS_DIR = BASE_DIR / "outputs"


def _timestamp_id() -> str:
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def _load_autofigure_module(script_path: Path):
    spec = importlib.util.spec_from_file_location("autofigure2_logicflow", str(script_path))
    if spec is None or spec.loader is None:
        return None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run_pipeline(
    method_text_path: Path,
    run_id: str | None = None,
    use_autofigure: bool = False,
    autofigure_script: Path | None = None,
    use_llm_logic: bool = True,
    use_llm_draft: bool = True,
    provider: str | None = None,
    api_key: str | None = None,
    base_url: str | None = None,
    logic_model: str | None = None,
    draft_model: str | None = None,
    stop_after: int = 0,
) -> Path:
    run_id = run_id or _timestamp_id()
    run_dir = OUTPUTS_DIR / f"run_{run_id}"
    run_dir.mkdir(parents=True, exist_ok=True)

    method_text = method_text_path.read_text(encoding="utf-8")

    llm_module = None
    if autofigure_script and autofigure_script.exists():
        llm_module = _load_autofigure_module(autofigure_script)

    provider_name = provider or "uniapi"
    if provider_name == "uniapi":
        # Avoid proxy-induced SSL EOF issues
        os.environ["NO_PROXY"] = "*"
        for key in ["http_proxy", "https_proxy", "all_proxy", "HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY"]:
            if key in os.environ:
                os.environ.pop(key)
    provider_config = {}
    if llm_module and hasattr(llm_module, "PROVIDER_CONFIGS"):
        provider_config = llm_module.PROVIDER_CONFIGS.get(provider_name, {})

    resolved_base_url = base_url or provider_config.get("base_url")
    if provider_name == "uniapi" and not resolved_base_url:
        resolved_base_url = os.getenv("UNIAPI_API_URL") or os.getenv("UNIAPI_BASE_URL")
    if provider_name == "uniapi" and resolved_base_url:
        if not resolved_base_url.rstrip("/").endswith("/v1"):
            resolved_base_url = resolved_base_url.rstrip("/") + "/v1"

    resolved_api_key = api_key
    if provider_name == "uniapi" and not resolved_api_key:
        resolved_api_key = os.getenv("UNIAPI_API_KEY")

    resolved_logic_model = logic_model or provider_config.get("default_svg_model", "")
    if provider_name == "uniapi" and not logic_model:
        resolved_logic_model = "gpt-5-mini"
    resolved_draft_model = draft_model or provider_config.get("default_image_model", "")

    if not resolved_api_key:
        raise RuntimeError("UNIAPI_API_KEY is missing (no API key resolved).")
    if not resolved_base_url:
        raise RuntimeError("UNIAPI_API_URL is missing (no base_url resolved).")

    logic_graph = extract_logic_graph(
        method_text,
        use_llm=use_llm_logic,
        llm_module=llm_module,
        provider=provider_name,
        api_key=resolved_api_key,
        base_url=resolved_base_url,
        model=resolved_logic_model,
    )
    logic_graph_path = run_dir / "logic_graph.json"
    logic_graph_path.write_text(json.dumps(logic_graph, indent=2, ensure_ascii=False), encoding="utf-8")
    if stop_after == 1:
        return run_dir

    figure_path = run_dir / "figure.png"
    draft_result = generate_draft_figure(
        logic_graph,
        figure_path,
        method_text_path=method_text_path,
        method_text=method_text,
        use_autofigure=use_autofigure,
        autofigure_script=autofigure_script,
        autofigure_output_dir=run_dir / "autofigure" if use_autofigure else None,
        use_llm=use_llm_draft,
        llm_module=llm_module,
        provider=provider_name,
        api_key=resolved_api_key,
        base_url=resolved_base_url,
        model=resolved_draft_model,
    )
    if stop_after == 2:
        return run_dir

    layout_plan = build_layout_plan(
        figure_path,
        logic_graph,
        boxlib_path=draft_result.boxlib_path,
    )
    layout_plan_path = run_dir / "layout_plan.json"
    layout_plan_path.write_text(json.dumps(layout_plan, indent=2, ensure_ascii=False), encoding="utf-8")
    if stop_after == 3:
        return run_dir

    template_svg_path = run_dir / "template.svg"
    generate_svg(layout_plan, template_svg_path)

    final_svg_path = run_dir / "final.svg"
    final_svg_path.write_text(template_svg_path.read_text(encoding="utf-8"), encoding="utf-8")

    drawio_path = run_dir / "diagram.drawio"
    export_drawio(layout_plan, figure_path, drawio_path)

    pptx_path = run_dir / "presentation.pptx"
    export_ppt(layout_plan, pptx_path)

    manifest = {
        "run_id": run_id,
        "artifacts": {
            "logic_graph": str(logic_graph_path),
            "figure": str(figure_path),
            "layout_plan": str(layout_plan_path),
            "template_svg": str(template_svg_path),
            "final_svg": str(final_svg_path),
            "drawio": str(drawio_path),
            "pptx": str(pptx_path),
        },
    }
    manifest_path = run_dir / "run_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")

    return run_dir


def main() -> None:
    parser = argparse.ArgumentParser(description="logicflow pipeline scaffold")
    parser.add_argument("--method_text", required=True, help="Path to method text file")
    parser.add_argument("--run_id", default=None, help="Optional run id")
    parser.add_argument("--use_autofigure", action="store_true", help="Use AutoFigure-Edit for draft generation")
    parser.add_argument("--autofigure_script", default=None, help="Path to AutoFigure-Edit autofigure2.py")
    parser.add_argument("--provider", default="uniapi", help="LLM provider (default: uniapi)")
    parser.add_argument("--api_key", default=None, help="LLM API key")
    parser.add_argument("--base_url", default=None, help="LLM base URL")
    parser.add_argument("--logic_model", default=None, help="LLM model for logic extraction")
    parser.add_argument("--draft_model", default=None, help="LLM model for draft image generation")
    # LLM is required; no fallback switches
    parser.add_argument("--stop_after", type=int, default=0, help="Stop after step (1-3). 0 runs full pipeline.")
    args = parser.parse_args()

    autofigure_script = Path(args.autofigure_script) if args.autofigure_script else None
    run_dir = run_pipeline(
        Path(args.method_text),
        run_id=args.run_id,
        use_autofigure=args.use_autofigure,
        autofigure_script=autofigure_script,
        use_llm_logic=True,
        use_llm_draft=True,
        provider=args.provider,
        api_key=args.api_key,
        base_url=args.base_url,
        logic_model=args.logic_model,
        draft_model=args.draft_model,
        stop_after=args.stop_after,
    )
    print(f"Run completed: {run_dir}")


if __name__ == "__main__":
    main()
