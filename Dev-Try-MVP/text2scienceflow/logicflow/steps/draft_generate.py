from __future__ import annotations

import json
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Optional, Any


@dataclass
class DraftResult:
    figure_path: Path
    autofigure_dir: Optional[Path] = None
    boxlib_path: Optional[Path] = None
    samed_path: Optional[Path] = None


def _try_autofigure(
    method_text_path: Path,
    output_dir: Path,
    autofigure_script: Path,
) -> DraftResult | None:
    cmd = [
        "python3",
        str(autofigure_script),
        "--method_file",
        str(method_text_path),
        "--output_dir",
        str(output_dir),
        "--stop_after",
        "2",
    ]
    subprocess.run(cmd, check=True)

    figure_path = output_dir / "figure.png"
    boxlib_path = output_dir / "boxlib.json"
    samed_path = output_dir / "samed.png"

    if not figure_path.exists():
        raise RuntimeError("AutoFigure-Edit did not produce figure.png")

    return DraftResult(
        figure_path=figure_path,
        autofigure_dir=output_dir,
        boxlib_path=boxlib_path if boxlib_path.exists() else None,
        samed_path=samed_path if samed_path.exists() else None,
    )


def _llm_draft_prompt(method_text: str, logic_graph: Dict) -> str:
    logic_json = json.dumps(logic_graph, ensure_ascii=False)
    return (
        "You are to generate a draft figure that strictly reflects the logical structure.\n"
        "Step 1: Read the logic_graph JSON (nodes + edges) and map it to a layout.\n"
        "Step 2: Draw a clear flow diagram to visualize the structure.\n"
        "Rules:\n"
        "- Do NOT invent steps or relations.\n"
        "- Preserve ordering and dependency from logic_graph.\n"
        "- Use clear arrows to show direction.\n"
        "- Keep layout readable and grouped by role.\n\n"
        f"logic_graph:\n{logic_json}\n\n"
        "Method text (for context only, do not add new steps):\n"
        f"\"\"\"\n{method_text}\n\"\"\"\n"
    )


def generate_draft_figure(
    logic_graph: Dict,
    output_path: Path,
    method_text_path: Optional[Path] = None,
    method_text: Optional[str] = None,
    use_autofigure: bool = False,
    autofigure_script: Optional[Path] = None,
    autofigure_output_dir: Optional[Path] = None,
    use_llm: bool = False,
    llm_module: Optional[Any] = None,
    provider: Optional[str] = None,
    api_key: Optional[str] = None,
    base_url: Optional[str] = None,
    model: Optional[str] = None,
) -> DraftResult:
    """
    Draft generator (no fallback).
    If use_autofigure is enabled, run AutoFigure-Edit to produce draft assets.
    Otherwise, use LLM-based image generation.
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)

    if use_autofigure:
        if not (method_text_path and autofigure_script and autofigure_script.exists()):
            raise RuntimeError("AutoFigure-Edit is required but not configured.")
        output_dir = autofigure_output_dir or (output_path.parent / "autofigure")
        output_dir.mkdir(parents=True, exist_ok=True)
        result = _try_autofigure(method_text_path, output_dir, autofigure_script)
        # Copy figure into pipeline run folder for consistency
        output_path.write_bytes(result.figure_path.read_bytes())
        return DraftResult(
            figure_path=output_path,
            autofigure_dir=output_dir,
            boxlib_path=result.boxlib_path,
            samed_path=result.samed_path,
        )

    if not (use_llm and llm_module and provider and api_key and base_url and model):
        raise RuntimeError("LLM draft generation is required but not configured.")

    text = method_text
    if text is None and method_text_path:
        text = method_text_path.read_text(encoding="utf-8")
    if not text:
        raise RuntimeError("method_text is empty; cannot generate draft.")

    prompt = _llm_draft_prompt(text, logic_graph)
    img = llm_module.call_llm_image_generation(
        prompt=prompt,
        api_key=api_key,
        model=model,
        base_url=base_url,
        provider=provider,
        reference_image=None,
    )
    if img is None:
        raise RuntimeError("LLM draft generation returned empty image.")

    img.save(str(output_path), format="PNG")
    return DraftResult(figure_path=output_path)
