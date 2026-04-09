"""
Minimal UNIAPI HTTP client implemented via `curl`.

This exists as a pragmatic fallback for environments where Python networking
cannot access local proxies or DNS reliably, while `curl` still works.
"""

from __future__ import annotations

import json
import os
import subprocess
from dataclasses import dataclass
from typing import Any, Dict, List, Optional


def normalize_api_base_url(base_url: str) -> str:
    base_url = base_url.strip()
    if not base_url:
        raise ValueError("base_url is empty")
    if base_url.endswith("/"):
        base_url = base_url[:-1]

    # OpenAI/UNIAPI compatibility path
    if base_url.endswith("/v1"):
        return base_url

    # Doubao Ark OpenAI-compatible path
    if base_url.endswith("/api/v3"):
        return base_url

    # Default behavior for plain host/path
    if not base_url.endswith("/v1"):
        base_url = f"{base_url}/v1"
    return base_url


@dataclass
class UniAPICurlClient:
    api_key: str
    base_url: str

    def __post_init__(self) -> None:
        if not self.api_key:
            raise ValueError("api_key is empty")
        self.base_url = normalize_api_base_url(self.base_url)

    def _post_json(self, path: str, payload: Dict[str, Any], timeout_s: int = 180) -> Dict[str, Any]:
        url = f"{self.base_url}{path}"
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")

        cmd = [
            "curl",
            "-sS",
            "--fail-with-body",
            "--max-time",
            str(timeout_s),
            "-X",
            "POST",
            "-H",
            f"Authorization: Bearer {self.api_key}",
            "-H",
            "Content-Type: application/json",
            "--data-binary",
            "@-",
            url,
        ]

        try:
            proc = subprocess.run(
                cmd,
                input=data,
                capture_output=True,
                check=False,
            )
        except FileNotFoundError as e:
            raise RuntimeError("curl not found in PATH") from e

        if proc.returncode != 0:
            stderr = proc.stderr.decode("utf-8", errors="replace").strip()
            stdout = proc.stdout.decode("utf-8", errors="replace").strip()
            msg = stderr or stdout or f"curl exit code {proc.returncode}"
            raise RuntimeError(f"UNIAPI curl request failed: {msg}")

        out = proc.stdout.decode("utf-8", errors="replace")
        try:
            return json.loads(out)
        except Exception as e:
            raise ValueError(f"UNIAPI returned non-JSON response: {out[:500]}") from e

    def chat_completions(
        self,
        model: str,
        messages: List[Dict[str, Any]],
        max_tokens: int,
        temperature: float = 0.0,
        response_format: Optional[Dict[str, Any]] = None,
    ) -> str:
        payload: Dict[str, Any] = {
            "model": model,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": temperature,
        }
        if response_format is not None:
            payload["response_format"] = response_format

        result = self._post_json("/chat/completions", payload, timeout_s=180)
        try:
            return result["choices"][0]["message"]["content"] or ""
        except Exception as e:
            raise ValueError(f"Unexpected chat response: {str(result)[:500]}") from e

    def images_generations(
        self,
        model: str,
        prompt: str,
        n: int,
        size: str,
        quality: str,
        response_format: Optional[str] = None,
    ) -> Dict[str, Any]:
        payload: Dict[str, Any] = {
            "model": model,
            "prompt": prompt,
            "n": n,
            "size": size,
            "quality": quality,
        }
        if response_format:
            payload["response_format"] = response_format
        return self._post_json("/images/generations", payload, timeout_s=240)


def use_curl_fallback() -> bool:
    return os.getenv("UNIAPI_USE_CURL", "").strip() in {"1", "true", "yes", "on"}
