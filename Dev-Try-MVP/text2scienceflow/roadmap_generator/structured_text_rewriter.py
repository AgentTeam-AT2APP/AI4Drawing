"""
Structured text rewriter for RoadmapGenerator.

Rewrite raw method text into a clear, logical, hierarchical outline for prompt input.
"""

from __future__ import annotations

import os
from typing import Optional

from openai import OpenAI

from uniapi_curl_client import (
    UniAPICurlClient,
    normalize_api_base_url,
    use_curl_fallback,
)


class StructuredTextRewriter:
    """Rewrite raw text into a structured outline."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        model: str = "gpt-5.1",
        use_curl: Optional[bool] = None,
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
        self.use_curl = use_curl_fallback() if use_curl is None else bool(use_curl)

    def rewrite(self, method_text: str) -> str:
        return self.rewrite_multi(
            method_text=method_text,
            levels=1,
            chunk_size=12000,
            overlap=0,
            group_size=3,
        )

    def rewrite_multi(
        self,
        method_text: str,
        levels: int = 3,
        chunk_size: int = 6000,
        overlap: int = 400,
        group_size: int = 3,
    ) -> str:
        if levels <= 1:
            text = method_text[:chunk_size]
            return self._rewrite_once(text, max_tokens=2000, stage="final")

        chunks = self._split_text(method_text, chunk_size=chunk_size, overlap=overlap)
        chunk_outputs = [
            self._rewrite_once(chunk, max_tokens=1200, stage="chunk")
            for chunk in chunks
        ]

        if levels == 2:
            merged = "\n\n".join(chunk_outputs)
            return self._rewrite_once(merged, max_tokens=1800, stage="final")

        # levels >= 3: chunk -> chapter -> global
        chapter_outputs = []
        for i in range(0, len(chunk_outputs), max(1, group_size)):
            group = "\n\n".join(chunk_outputs[i:i + group_size])
            chapter_outputs.append(self._rewrite_once(group, max_tokens=1200, stage="chapter"))

        merged = "\n\n".join(chapter_outputs)
        return self._rewrite_once(merged, max_tokens=2000, stage="final")

    def _rewrite_once(self, text: str, max_tokens: int, stage: str) -> str:
        if stage == "chunk":
            prompt = """
Rewrite this part to be logically clear and well organized.
Focus on clarity and structure, but do not force a rigid template.
""".strip()
        elif stage == "chapter":
            prompt = """
Consolidate the following summaries into a clear, structured section summary.
Keep it concise and logically organized.
""".strip()
        else:
            prompt = """
Rewrite into a single, logically clear, well organized structured text.
Focus on clarity and structure, but do not force a rigid template.
""".strip()

        messages = [{"role": "user", "content": f"{prompt}\n\nINPUT TEXT:\n{text}"}]

        if self.use_curl:
            content = self.curl_client.chat_completions(
                model=self.model,
                messages=messages,
                max_tokens=max_tokens,
                temperature=0.2,
            )
            return content.strip()

        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            max_tokens=max_tokens,
            temperature=0.2,
        )
        return (response.choices[0].message.content or "").strip()

    @staticmethod
    def _split_text(text: str, chunk_size: int, overlap: int) -> list[str]:
        if chunk_size <= 0:
            return [text]
        overlap = max(0, min(overlap, chunk_size - 1))
        chunks = []
        start = 0
        while start < len(text):
            end = min(len(text), start + chunk_size)
            chunks.append(text[start:end])
            if end >= len(text):
                break
            start = end - overlap
        return chunks
