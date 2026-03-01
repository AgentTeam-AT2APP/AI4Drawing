"""
Structured extractor for roadmap data from method text using LLM.
"""

import json
import os
from typing import List, Dict, Any, Optional

from openai import OpenAI
from .schemas import Roadmap, CenterGroup, RoadmapItem, FlexibleRoadmap
from .prompts import build_extraction_prompt, build_flexible_prompt
from uniapi_curl_client import UniAPICurlClient, use_curl_fallback


class StructuredExtractor:
    """Extract structured roadmap data from method text using LLM."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        model: str = "gpt-4o",
        use_curl: Optional[bool] = None,
    ):
        """
        Initialize the extractor.

        Args:
            api_key: API key (defaults to UNIAPI_API_KEY)
            base_url: API base URL (defaults to UNIAPI_API_URL)
            model: Model name (default: gpt-4o)
            use_curl: Use `curl` fallback client (default: env UNIAPI_USE_CURL)
        """
        self.api_key = api_key or os.getenv("UNIAPI_API_KEY")
        self.base_url = base_url or os.getenv("UNIAPI_API_URL")

        if not self.api_key:
            raise ValueError("UNIAPI_API_KEY not found. Set env variable or pass api_key parameter.")
        if not self.base_url:
            raise ValueError("UNIAPI_API_URL not found. Set env variable or pass base_url parameter.")

        self.use_curl = use_curl_fallback() if use_curl is None else bool(use_curl)

        # Ensure base_url ends with /v1 if not already present
        if not self.base_url.endswith('/v1'):
            if not self.base_url.endswith('/'):
                self.base_url += '/v1'
            else:
                self.base_url += 'v1'

        self.client = OpenAI(api_key=self.api_key, base_url=self.base_url)
        self.curl_client = UniAPICurlClient(api_key=self.api_key, base_url=self.base_url)
        self.model = model

    def extract(self, method_text: str, examples: List[Dict[Any, Any]]) -> Roadmap:
        """
        Extract structured roadmap from method text.

        Args:
            method_text: Raw research method text
            examples: Example roadmap structures for few-shot learning

        Returns:
            Validated Roadmap object

        Process:
            1. Build prompt
            2. Call LLM
            3. Parse JSON
            4. Validate schema
            5. Post-processing validation
        """

        # Step 1: Build prompt
        print("[1/5] 构建 Prompt...")
        prompt = build_extraction_prompt(method_text, examples)
        print(f"  Prompt length: {len(prompt)} chars")

        # Step 2: Call LLM
        print("[2/5] 调用 LLM...")
        try:
            if self.use_curl:
                content = self.curl_client.chat_completions(
                    model=self.model,
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens=5000,
                    temperature=0.0,
                    response_format={"type": "json_object"},
                )
                response = None
            else:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens=5000,
                    temperature=0.0,
                    response_format={"type": "json_object"},
                )
                content = response.choices[0].message.content
        except Exception as e:
            print(f"  ❌ LLM 调用失败: {e}")
            raise

        print(f"  ✓ LLM 返回成功")
        if response is not None:
            print(f"  Debug: response.choices length = {len(response.choices)}")
            print(f"  Debug: finish_reason = {response.choices[0].finish_reason if response.choices else 'N/A'}")

        # Step 3: Parse JSON
        print("[3/5] 解析 JSON...")
        try:
            if response is not None:
                message = response.choices[0].message
                print(f"  Debug: message.role = {message.role}")
            print(f"  Debug: content type = {type(content)}")
            print(f"  Debug: content length = {len(content) if content else 0}")
            if content:
                print(f"  Debug: content preview = {content[:200]}")
            else:
                print(f"  Debug: content is None or empty!")
                if response is not None:
                    print(f"  Debug: message attributes = {dir(message)}")
                    # Check if there's a refusal
                    if hasattr(message, 'refusal') and message.refusal:
                        print(f"  Debug: REFUSAL = {message.refusal}")
            roadmap_dict = json.loads(content)
        except json.JSONDecodeError as e:
            print(f"  ❌ JSON 解析失败: {e}")
            print(f"  Raw content: {content[:500] if content else 'NONE'}...")
            raise

        print(f"  ✓ JSON 解析成功")

        # Step 4: Validate schema
        print("[4/5] 验证 Schema...")
        try:
            roadmap = Roadmap(**roadmap_dict)
        except Exception as e:
            print(f"  ❌ Schema 验证失败: {e}")
            print(f"  Roadmap dict keys: {list(roadmap_dict.keys())}")
            raise

        print(f"  ✓ Schema 验证通过 ({len(roadmap.stages)} stages)")

        # Step 5: Post-processing validation
        print("[5/5] 后处理验证...")
        roadmap = self._validate_and_fix(roadmap, method_text)

        print("✅ 抽取完成!")
        return roadmap

    def extract_flexible(
        self,
        method_text: str,
        examples: Optional[List[Dict[Any, Any]]] = None
    ) -> FlexibleRoadmap:
        """
        Extract flexible roadmap from method text.

        Args:
            method_text: Raw research method text
            examples: Few-shot examples (optional)

        Returns:
            Validated FlexibleRoadmap object
        """

        # Step 1: Build flexible prompt
        print("[1/5] 构建灵活 Prompt...")
        prompt = build_flexible_prompt(method_text, examples or [])
        print(f"  Prompt length: {len(prompt)} chars")

        # Step 2: Call LLM
        print("[2/5] 调用 LLM...")
        try:
            if self.use_curl:
                content = self.curl_client.chat_completions(
                    model=self.model,
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens=6000,
                    temperature=0.0,
                    response_format={"type": "json_object"},
                )
            else:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens=6000,
                    temperature=0.0,
                    response_format={"type": "json_object"},
                )
                content = response.choices[0].message.content
        except Exception as e:
            print(f"  ❌ LLM 调用失败: {e}")
            raise

        print("  ✓ LLM 返回成功")

        # Step 3: Parse JSON
        print("[3/5] 解析 JSON...")
        try:
            roadmap_dict = json.loads(content)
        except json.JSONDecodeError as e:
            print(f"  ❌ JSON 解析失败: {e}")
            raise

        # Normalize connections
        roadmap_dict["connections"] = self._normalize_connections(
            roadmap_dict.get("connections", [])
        )

        # Fill optional fields
        roadmap_dict.setdefault("structure_type", "custom")

        # Step 4: Validate schema
        print("[4/5] 验证 Schema...")
        roadmap = FlexibleRoadmap(**roadmap_dict)

        # Step 5: Post-processing validation
        print("[5/5] 后处理验证...")
        roadmap.validate_id_uniqueness()
        if not roadmap.description:
            roadmap.description = f"{roadmap.title} - {roadmap.structure_type}"

        print("✅ 灵活抽取完成!")
        return roadmap

    def _validate_and_fix(self, roadmap: Roadmap, text: str) -> Roadmap:
        """
        Validate and fix roadmap structure.

        Similar to validate_and_fix_logic_graph in logicflow:
        1. Validate each stage has at least 1 group
        2. Validate stage_connections
        3. Validate internal_flow (already validated by Pydantic)
        """

        # 1. Validate groups
        for stage in roadmap.stages:
            if len(stage.center_column.groups) == 0:
                print(f"  ⚠️  Stage {stage.id} has no groups, adding default")
                stage.center_column.groups.append(
                    CenterGroup(
                        id=f"{stage.id}_G1",
                        items=[RoadmapItem(label="待补充内容")]
                    )
                )

        # 2. Validate stage_connections
        stage_ids = {s.id for s in roadmap.stages}
        valid_connections = []

        for conn in roadmap.stage_connections:
            if conn.from_ in stage_ids and conn.to in stage_ids:
                valid_connections.append(conn)
            else:
                print(f"  ⚠️  Invalid connection: {conn.from_} → {conn.to}")

        # If no valid connections, generate default sequential connections
        if len(valid_connections) == 0 and len(roadmap.stages) > 1:
            print("  ℹ️  生成默认阶段连接")
            from .schemas import StageConnection
            stage_list = list(roadmap.stages)
            for i in range(len(stage_list) - 1):
                valid_connections.append(
                    StageConnection(
                        from_=stage_list[i].id,
                        to=stage_list[i + 1].id,
                        type="vertical"
                    )
                )

        roadmap.stage_connections = valid_connections

        print(f"  ✓ 验证通过 ({len(roadmap.stages)} stages, {len(valid_connections)} connections)")
        return roadmap

    @staticmethod
    def _normalize_connections(connections: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Normalize connection keys and drop incomplete entries."""
        normalized = []
        for conn in connections or []:
            if not isinstance(conn, dict):
                continue
            if "from_node" not in conn and "from" in conn:
                conn["from_node"] = conn["from"]
            if "to_node" not in conn and "to" in conn:
                conn["to_node"] = conn["to"]
            if conn.get("from_node") and conn.get("to_node"):
                normalized.append(conn)
        return normalized
