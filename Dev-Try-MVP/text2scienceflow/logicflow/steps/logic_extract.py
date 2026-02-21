from __future__ import annotations

from dataclasses import dataclass
from typing import List, Dict, Optional, Any
from pathlib import Path

import json
import re


@dataclass
class LogicNode:
    id: str
    label: str
    role: str = ""
    notes: str = ""


@dataclass
class LogicEdge:
    from_id: str
    to_id: str
    type: str = "sequence"


ROLE_KEYWORDS = [
    ("background", ["background", "motivation", "problem", "challenge", "pain"]),
    ("method", ["method", "approach", "framework", "pipeline", "model"]),
    ("experiment", ["experiment", "evaluation", "analysis", "verify", "test"]),
    ("result", ["result", "outcome", "conclusion", "impact"]),
]


def _infer_role(text: str) -> str:
    lower = text.lower()
    for role, keys in ROLE_KEYWORDS:
        if any(k in lower for k in keys):
            return role
    return "step"


def _extract_json_block(text: str) -> Optional[Dict[str, Any]]:
    # try direct json
    try:
        return json.loads(text)
    except Exception:
        pass

    # try to locate first JSON object
    match = re.search(r"\{[\s\S]*\}", text)
    if not match:
        return None
    try:
        return json.loads(match.group(0))
    except Exception:
        return None


def _llm_logic_prompt(method_text: str, max_chars: int = 1000) -> str:
    if len(method_text) > max_chars:
        method_text = method_text[:max_chars]
    return (
        "Extract a concise logical structure from the method text and return JSON only.\n\n"
        "Output JSON schema:\n"
        "{\n"
        "  \"nodes\": [{\"id\": \"N01\", \"label\": \"...\", \"role\": \"...\", \"notes\": \"...\"}, ...],\n"
        "  \"edges\": [{\"from\": \"N01\", \"to\": \"N02\", \"type\": \"sequence\"}, ...]\n"
        "}\n\n"
        "Rules:\n"
        "- Do NOT invent steps.\n"
        "- Preserve ordering and dependency.\n"
        "- Keep node labels short (<= 12 words).\n"
        "- Output JSON only. No reasoning.\n\n"
        "Method text:\n"
        "\"\"\"\n"
        f"{method_text}\n"
        "\"\"\"\n"
    )


def validate_and_fix_logic_graph(
    graph: Dict,
    text: str,
    provider: str,
    api_key: str,
    base_url: str,
    model: str,
    llm_module: Optional[Any] = None,
) -> Dict:
    """
    验证 logic_graph，如果 edges 为空则二次调用 LLM 提取

    这是最小必要改进：确保 edges 非空
    """
    nodes = graph.get("nodes", [])
    edges = graph.get("edges", [])

    # 1. 验证节点
    if len(nodes) < 1:
        raise ValueError("逻辑图必须至少有 1 个节点")

    node_ids = {n.get("id") for n in nodes}

    # 2. 验证边引用
    valid_edges = []
    for edge in edges:
        from_id = edge.get("from")
        to_id = edge.get("to")

        if from_id in node_ids and to_id in node_ids:
            valid_edges.append(edge)
        else:
            print(f"[WARN] 无效边: {edge}")

    # 3. 如果 edges 为空，二次提取（核心改进）
    if len(valid_edges) == 0:
        print("[INFO] edges 为空，二次提取...")

        edges_prompt = f"""
        Based on these nodes, extract the logical relationships (edges).

        Nodes:
        {json.dumps(nodes, indent=2)}

        Original text:
        {text[:2000]}

        Output JSON array of edges with this structure:
        [
          {{"from": "N01", "to": "N02", "type": "sequence"}},
          ...
        ]

        Rules:
        - from/to must match node IDs above
        - At least 1 edge required
        - Output ONLY JSON array
        """

        try:
            content = None
            if provider == "uniapi":
                from openai import OpenAI
                client = OpenAI(base_url=base_url, api_key=api_key)

                if model.startswith("gpt-5"):
                    resp = client.responses.create(
                        model=model,
                        input=edges_prompt,
                        max_output_tokens=500,
                        reasoning={"effort": "low"},
                    )
                    for item in resp.output or []:
                        if getattr(item, "type", None) == "message":
                            for part in getattr(item, "content", []) or []:
                                if getattr(part, "type", None) == "output_text":
                                    content = part.text
                                    break
                else:
                    resp = client.chat.completions.create(
                        model=model,
                        messages=[{"role": "user", "content": edges_prompt}],
                        max_tokens=500,
                    )
                    if resp.choices:
                        content = resp.choices[0].message.content
            else:
                content = llm_module.call_llm_text(
                    prompt=edges_prompt,
                    api_key=api_key,
                    model=model,
                    base_url=base_url,
                    provider=provider,
                    max_tokens=500,
                )

            if content:
                # Try to parse as JSON array
                edges_array = _extract_json_block(content)
                if not isinstance(edges_array, list):
                    # Maybe it's wrapped in {"edges": [...]}
                    if isinstance(edges_array, dict) and "edges" in edges_array:
                        edges_array = edges_array["edges"]

                if isinstance(edges_array, list):
                    # 再次验证
                    for edge in edges_array:
                        if edge.get("from") in node_ids and edge.get("to") in node_ids:
                            valid_edges.append(edge)
                    print(f"[INFO] 二次提取成功，得到 {len(valid_edges)} 条边")

        except Exception as e:
            print(f"[ERROR] 二次提取失败: {e}")

    # 4. 最终检查
    if len(valid_edges) == 0:
        # 生成默认的顺序边（兜底）
        print("[WARN] 仍无有效边，生成默认顺序连接")
        node_list = list(nodes)
        for i in range(len(node_list) - 1):
            valid_edges.append({
                "from": node_list[i]["id"],
                "to": node_list[i + 1]["id"],
                "type": "sequence"
            })
        print(f"[INFO] 生成了 {len(valid_edges)} 条默认顺序边")

    return {
        "nodes": nodes,
        "edges": valid_edges
    }

def extract_logic_graph(
    text: str,
    use_llm: bool = False,
    llm_module: Optional[Any] = None,
    provider: Optional[str] = None,
    api_key: Optional[str] = None,
    base_url: Optional[str] = None,
    model: Optional[str] = None,
) -> Dict:
    """
    LLM-based logic extraction only.
    """
    if not (use_llm and llm_module and provider and api_key and base_url and model):
        raise RuntimeError("LLM logic extraction is required but not configured.")

    prompt = _llm_logic_prompt(text)
    content = None
    if provider == "uniapi":
        from openai import OpenAI

        client = OpenAI(base_url=base_url, api_key=api_key)
        if model.startswith("gpt-5"):
            resp = client.responses.create(
                model=model,
                input=prompt,
                max_output_tokens=400,
                reasoning={"effort": "low"},
            )
            content = None
            try:
                for item in resp.output or []:
                    if getattr(item, "type", None) == "message":
                        for part in getattr(item, "content", []) or []:
                            if getattr(part, "type", None) == "output_text":
                                content = part.text
                                break
            except Exception:
                content = None
        else:
            resp = client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=400,
                temperature=0.2,
                response_format={"type": "json_object"},
            )
            if resp.choices:
                content = resp.choices[0].message.content
        if not content:
            try:
                dump = resp.model_dump() if hasattr(resp, "model_dump") else str(resp)
                Path("/tmp/logicflow_logic_extract_resp.json").write_text(
                    json.dumps(dump, ensure_ascii=False, indent=2) if isinstance(dump, dict) else str(dump),
                    encoding="utf-8",
                )
            except Exception:
                pass
    else:
        content = llm_module.call_llm_text(
            prompt=prompt,
            api_key=api_key,
            model=model,
            base_url=base_url,
            provider=provider,
            max_tokens=400,
            temperature=0.2,
        )
    if not content:
        retry_prompt = (
            "Return ONLY valid JSON with keys 'nodes' and 'edges'. "
            "No prose, no markdown.\n"
            + prompt
        )
        if provider == "uniapi":
            from openai import OpenAI
            client = OpenAI(base_url=base_url, api_key=api_key)
            if model.startswith("gpt-5"):
                resp = client.responses.create(
                    model=model,
                    input=retry_prompt,
                    max_output_tokens=400,
                    reasoning={"effort": "low"},
                )
                content = None
                try:
                    for item in resp.output or []:
                        if getattr(item, "type", None) == "message":
                            for part in getattr(item, "content", []) or []:
                                if getattr(part, "type", None) == "output_text":
                                    content = part.text
                                    break
                except Exception:
                    content = None
            else:
                resp = client.chat.completions.create(
                    model=model,
                    messages=[{"role": "user", "content": retry_prompt}],
                    max_tokens=400,
                    temperature=0.0,
                    response_format={"type": "json_object"},
                )
                if resp.choices:
                    content = resp.choices[0].message.content
        else:
            content = llm_module.call_llm_text(
                prompt=retry_prompt,
                api_key=api_key,
                model=model,
                base_url=base_url,
                provider=provider,
                max_tokens=400,
                temperature=0.0,
            )
    if not content:
        try:
            Path("/tmp/logicflow_logic_extract_empty.txt").write_text(
                f"provider={provider}\nmodel={model}\nbase_url={base_url}\n",
                encoding="utf-8",
            )
        except Exception:
            pass
        raise RuntimeError("LLM returned empty content for logic extraction.")

    parsed = _extract_json_block(content)
    if not parsed or not isinstance(parsed.get("nodes"), list):
        fix_prompt = (
            "Convert the following content into valid JSON with keys 'nodes' and 'edges'. "
            "Return JSON only.\n\nCONTENT:\n" + content
        )
        if provider == "uniapi":
            from openai import OpenAI
            client = OpenAI(base_url=base_url, api_key=api_key)
            if model.startswith("gpt-5"):
                resp = client.responses.create(
                    model=model,
                    input=fix_prompt,
                    max_output_tokens=400,
                    reasoning={"effort": "low"},
                )
                fixed = None
                try:
                    for item in resp.output or []:
                        if getattr(item, "type", None) == "message":
                            for part in getattr(item, "content", []) or []:
                                if getattr(part, "type", None) == "output_text":
                                    fixed = part.text
                                    break
                except Exception:
                    fixed = None
            else:
                resp = client.chat.completions.create(
                    model=model,
                    messages=[{"role": "user", "content": fix_prompt}],
                    max_tokens=400,
                    temperature=0.0,
                    response_format={"type": "json_object"},
                )
                fixed = resp.choices[0].message.content if resp.choices else None
        else:
            fixed = llm_module.call_llm_text(
                prompt=fix_prompt,
                api_key=api_key,
                model=model,
                base_url=base_url,
                provider=provider,
                max_tokens=400,
                temperature=0.0,
            )
        parsed = _extract_json_block(fixed or "")
    if not parsed or not isinstance(parsed.get("nodes"), list):
        try:
            Path("/tmp/logicflow_logic_extract_content.txt").write_text(content or "", encoding="utf-8")
        except Exception:
            pass
        raise RuntimeError("Failed to parse logic_graph JSON from LLM response.")

    # ===== 新增验证步骤：确保 edges 非空 =====
    validated = validate_and_fix_logic_graph(
        graph=parsed,
        text=text,
        provider=provider,
        api_key=api_key,
        base_url=base_url,
        model=model,
        llm_module=llm_module,
    )

    return validated
