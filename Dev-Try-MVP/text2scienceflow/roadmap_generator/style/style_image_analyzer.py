"""
Analyze a style reference image and convert it to a 9-dimension style description.
"""

from __future__ import annotations

import base64
import mimetypes
import os
from pathlib import Path
from typing import Any, Dict, Optional

from openai import OpenAI

from .style_dimensions import StyleDimensions
from uniapi_curl_client import (
    UniAPICurlClient,
    normalize_api_base_url,
    use_curl_fallback,
)


class StyleImageAnalyzer:
    """Analyze a style reference image and return summary + style dimensions."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        model: str = "gpt-5.1",
    ) -> None:
        # self.api_key = api_key or os.getenv("UNIAPI_API_KEY")
        # self.base_url = base_url or os.getenv("UNIAPI_API_URL")
        self.api_key = api_key or os.getenv("DOUBAO_API_KEY")
        self.base_url = base_url or os.getenv("DOUBAO_API_URL")
        if not self.api_key:
            raise ValueError("DOUBAO_API_KEY not found. Set env variable or pass api_key parameter.")
        if not self.base_url:
            raise ValueError("DOUBAO_API_URL not found. Set env variable or pass base_url parameter.")

        self.base_url = normalize_api_base_url(self.base_url)

        self.client = OpenAI(api_key=self.api_key, base_url=self.base_url)
        self.curl_client = UniAPICurlClient(api_key=self.api_key, base_url=self.base_url)
        self.model = model
        self.use_curl = use_curl_fallback()

    @staticmethod
    def _allowed_values() -> Dict[str, set[str]]:
        return {
            "visual_medium": set(StyleDimensions.VISUAL_MEDIUM.keys()),
            "shadow": set(StyleDimensions.SHADOW_STYLE.keys()),
            "color_scheme": set(StyleDimensions.COLOR_SCHEME.keys()),
            "saturation": set(StyleDimensions.SATURATION.keys()),
            "font_type": set(StyleDimensions.FONT_TYPE.keys()),
            "typography_density": set(StyleDimensions.TYPOGRAPHY_DENSITY.keys()),
            "shape_style": set(StyleDimensions.SHAPE_STYLE.keys()),
            "container_type": set(StyleDimensions.CONTAINER_TYPE.keys()),
            "line_weight": set(StyleDimensions.LINE_WEIGHT.keys()),
            "line_style": set(StyleDimensions.LINE_STYLE.keys()),
            "connection_type": set(StyleDimensions.CONNECTION_TYPE.keys()),
            "icon_style": set(StyleDimensions.ICON_STYLE.keys()),
            "structure_type": set(StyleDimensions.STRUCTURE_TYPE.keys()),
            "info_density": set(StyleDimensions.INFO_DENSITY.keys()),
            "whitespace": set(StyleDimensions.WHITESPACE.keys()),
            "alignment": set(StyleDimensions.ALIGNMENT.keys()),
            "scene_tag": set(StyleDimensions.SCENE_TAG.keys()),
        }

    def analyze(self, image_path: Path | str) -> Dict[str, Any]:
        """
        Analyze a style reference image and return:
            {"summary": str, "dimensions": Dict[str, str]}
        """
        path = Path(image_path)
        if not path.exists():
            raise FileNotFoundError(f"Style image not found: {path}")

        mime, _ = mimetypes.guess_type(path.name)
        if mime not in {"image/png", "image/jpeg", "image/jpg"}:
            raise ValueError("Unsupported image type. Use png/jpg/jpeg.")

        image_bytes = path.read_bytes()
        image_base64 = base64.b64encode(image_bytes).decode("utf-8")
        data_url = f"data:{mime};base64,{image_base64}"

        prompt = f"""
You are a style analyst. Analyze the reference image and output ONLY JSON with:
1) "summary": short style summary in Chinese (<= 40 words)
2) "dimensions": a dict of the 9-dimension style system

Rules:
- keys must be exactly from this list:
  {", ".join(StyleDimensions.DIMENSIONS)}
- values must be from the allowed options below (use the keys, not the Chinese labels):
  visual_medium: {sorted(StyleDimensions.VISUAL_MEDIUM.keys())}
  shadow: {sorted(StyleDimensions.SHADOW_STYLE.keys())}
  color_scheme: {sorted(StyleDimensions.COLOR_SCHEME.keys())}
  saturation: {sorted(StyleDimensions.SATURATION.keys())}
  font_type: {sorted(StyleDimensions.FONT_TYPE.keys())}
  typography_density: {sorted(StyleDimensions.TYPOGRAPHY_DENSITY.keys())}
  shape_style: {sorted(StyleDimensions.SHAPE_STYLE.keys())}
  container_type: {sorted(StyleDimensions.CONTAINER_TYPE.keys())}
  line_weight: {sorted(StyleDimensions.LINE_WEIGHT.keys())}
  line_style: {sorted(StyleDimensions.LINE_STYLE.keys())}
  connection_type: {sorted(StyleDimensions.CONNECTION_TYPE.keys())}
  icon_style: {sorted(StyleDimensions.ICON_STYLE.keys())}
  structure_type: {sorted(StyleDimensions.STRUCTURE_TYPE.keys())}
  info_density: {sorted(StyleDimensions.INFO_DENSITY.keys())}
  whitespace: {sorted(StyleDimensions.WHITESPACE.keys())}
  alignment: {sorted(StyleDimensions.ALIGNMENT.keys())}
  scene_tag: {sorted(StyleDimensions.SCENE_TAG.keys())}

If uncertain, pick the closest option. Return valid JSON only.
""".strip()

        try:
            if self.use_curl:
                # UNIAPI curl fallback: send the image as OpenAI-compatible content blocks
                content = self.curl_client.chat_completions(
                    model=self.model,
                    messages=[
                        {
                            "role": "user",
                            "content": [
                                {"type": "text", "text": prompt},
                                {"type": "image_url", "image_url": {"url": data_url}},
                            ],
                        }
                    ],
                    max_tokens=800,
                    temperature=0.0,
                    response_format={"type": "json_object"},
                )
            else:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {
                            "role": "user",
                            "content": [
                                {"type": "text", "text": prompt},
                                {"type": "image_url", "image_url": {"url": data_url}},
                            ],
                        }
                    ],
                    max_tokens=800,
                    temperature=0.0,
                    response_format={"type": "json_object"},
                )
                content = response.choices[0].message.content
        except Exception as e:
            raise RuntimeError(f"Style image analysis failed: {e}") from e

        try:
            import json
            result = json.loads(content)
        except Exception as e:
            raise ValueError(f"Invalid JSON from style analyzer: {content}") from e

        summary = result.get("summary", "")
        dimensions = result.get("dimensions", {})
        if not isinstance(dimensions, dict):
            raise ValueError("Style analyzer returned invalid dimensions.")

        allowed = self._allowed_values()
        cleaned: Dict[str, str] = {}
        for key, value in dimensions.items():
            if key not in StyleDimensions.DIMENSIONS:
                continue
            if value is None:
                continue
            normalized = str(value).strip()
            if normalized not in allowed.get(key, set()):
                lowered = normalized.lower()
                if lowered in allowed.get(key, set()):
                    cleaned[key] = lowered
                else:
                    continue
            else:
                cleaned[key] = normalized

        return {"summary": summary, "dimensions": cleaned}
