"""
Constrained Image Generator - Complete Pipeline
结构化JSON → 约束Prompt → nanobanana图像生成
"""

import json
from pathlib import Path
from typing import Optional, List, Dict, Any

from extractors.structured_extractor import StructuredExtractor
from extractors.schemas import Roadmap
from prompt_builder import PromptBuilder
from generators.nanobanana_generator import NanobananaGenerator


class ConstrainedImageGenerator:
    """JSON约束文生图生成器"""

    def __init__(
        self,
        api_key: str,
        base_url: str,
        extraction_model: str = "gpt-5.1",
        image_model: str = "gemini-nano-banana-2",
        style: str = "academic"
    ):
        """
        初始化生成器

        Args:
            api_key: UNIAPI API Key
            base_url: UNIAPI Base URL
            extraction_model: LLM抽取模型（默认：gpt-5.1）
            image_model: 文生图模型（默认：gemini-nano-banana-2）
            style: 图表风格（academic/business/hand_drawn）
        """
        print("="*70)
        print("CONSTRAINED IMAGE GENERATOR - INITIALIZATION")
        print("="*70)

        # Phase 1: 结构化抽取
        print("\n[Component 1] StructuredExtractor")
        self.extractor = StructuredExtractor(api_key, base_url, extraction_model)
        print(f"   ✓ Model: {extraction_model}")

        # Phase 2: Prompt构造
        print("\n[Component 2] PromptBuilder")
        self.prompt_builder = PromptBuilder(style=style)
        print(f"   ✓ Style: {style}")

        # Phase 3: 图像生成
        print("\n[Component 3] NanobananaGenerator")
        self.image_generator = NanobananaGenerator(
            api_key=api_key,
            base_url=base_url,
            model=image_model
        )

        print("\n" + "="*70)
        print("✅ INITIALIZATION COMPLETE")
        print("="*70)

    def generate(
        self,
        method_text: str,
        output_dir: Path,
        example_data: Optional[List[Dict[Any, Any]]] = None,
        image_size: str = "1024x1024",
        image_quality: str = "standard",
        save_intermediate: bool = True
    ) -> Dict[str, Path]:
        """
        从文本生成流程图/路线图

        Args:
            method_text: 研究方法文本
            output_dir: 输出目录
            example_data: Few-shot示例（可选）
            image_size: 图像尺寸（1024x1024, 1792x1024, 1024x1792）
            image_quality: 图像质量（standard, hd）
            save_intermediate: 是否保存中间结果（JSON, Prompt）

        Returns:
            生成文件的路径字典 {"json": Path, "prompt": Path, "image": Path}
        """
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        print("\n" + "="*70)
        print("JSON-CONSTRAINED IMAGE GENERATION PIPELINE")
        print("="*70)

        outputs = {}

        # ======================================================================
        # Phase 1: 结构化抽取
        # ======================================================================
        print("\n" + "="*70)
        print("[PHASE 1/3] STRUCTURED EXTRACTION")
        print("="*70)

        try:
            roadmap: Roadmap = self.extractor.extract(
                method_text,
                example_data or []
            )
            print(f"\n✅ Extraction successful!")
            print(f"   Title: {roadmap.title}")
            print(f"   Stages: {len(roadmap.stages)}")
            print(f"   Connections: {len(roadmap.stage_connections)}")

            # 统计节点数量
            total_items = 0
            for stage in roadmap.stages:
                total_items += len(stage.left_column.items)
                for group in stage.center_column.groups:
                    total_items += len(group.items)
                total_items += len(stage.right_column.items)

            print(f"   Total items: {total_items}")

        except Exception as e:
            print(f"\n❌ Extraction failed: {e}")
            raise

        # 保存JSON
        if save_intermediate:
            json_path = output_dir / "roadmap_structure.json"
            json_path.write_text(
                roadmap.model_dump_json(indent=2, by_alias=True),
                encoding="utf-8"
            )
            outputs["json"] = json_path
            print(f"\n💾 Saved structure: {json_path}")

        # ======================================================================
        # Phase 2: Prompt构造
        # ======================================================================
        print("\n" + "="*70)
        print("[PHASE 2/3] PROMPT CONSTRUCTION")
        print("="*70)

        try:
            roadmap_dict = roadmap.model_dump(by_alias=True)
            prompt = self.prompt_builder.build_prompt(roadmap_dict)

            print(f"\n✅ Prompt generated!")
            print(f"   Length: {len(prompt)} characters")
            print(f"   Lines: {len(prompt.split(chr(10)))}")

            # 显示Prompt预览
            preview_lines = prompt.split('\n')[:20]
            print(f"\n📝 Prompt preview (first 20 lines):")
            print("-" * 70)
            for line in preview_lines:
                print(f"   {line}")
            print("-" * 70)

        except Exception as e:
            print(f"\n❌ Prompt construction failed: {e}")
            raise

        # 保存Prompt
        if save_intermediate:
            prompt_path = output_dir / "generation_prompt.txt"
            prompt_path.write_text(prompt, encoding="utf-8")
            outputs["prompt"] = prompt_path
            print(f"\n💾 Saved prompt: {prompt_path}")

        # ======================================================================
        # Phase 3: 图像生成
        # ======================================================================
        print("\n" + "="*70)
        print("[PHASE 3/3] IMAGE GENERATION")
        print("="*70)

        try:
            image_path = self.image_generator.generate_image(
                prompt=prompt,
                output_path=output_dir / "generated_diagram.png",
                size=image_size,
                quality=image_quality,
                response_format="b64_json"
            )

            outputs["image"] = image_path

        except Exception as e:
            print(f"\n❌ Image generation failed: {e}")
            raise

        # ======================================================================
        # 完成
        # ======================================================================
        print("\n" + "="*70)
        print("✅ GENERATION COMPLETE!")
        print("="*70)

        print("\n📦 Generated files:")
        for file_type, file_path in outputs.items():
            file_size = file_path.stat().st_size / 1024
            print(f"   {file_type.upper():8s}: {file_path} ({file_size:.1f} KB)")

        return outputs

    def set_style(self, style: str):
        """设置图表风格"""
        self.prompt_builder.style = style
        print(f"✅ Style changed to: {style}")


def test_constrained_generator():
    """测试完整Pipeline"""
    print("="*70)
    print("CONSTRAINED IMAGE GENERATOR - FULL PIPELINE TEST")
    print("="*70)

    # 初始化生成器
    generator = ConstrainedImageGenerator(
        api_key=None,  # 从环境变量读取
        base_url=None,  # 从环境变量读取
        extraction_model="gpt-5.1",
        image_model="gemini-nano-banana-2",
        style="academic"
    )

    # 测试文本（简单的三阶段研究路线图）
    method_text = """
本研究分为三个阶段：

第一阶段：研究理论构成
研究背景：分析当前AI在教育领域的应用现状
问题剖析：识别关键问题和挑战
研究基础：梳理相关理论基础

研究内容包括：
1. 文献综述：系统梳理国内外相关研究
2. 理论模型：构建AI教育应用理论框架
3. 假设提出：提出研究假设

采用的方法：文献研究法、理论分析法

第二阶段：研究设计
研究设想：提出AI+教育的具体应用方案
研究思路：明确研究路径和方法

研究内容包括：
1. 实验设计：设计对照实验
2. 变量控制：确定自变量和因变量
3. 数据采集：制定数据收集方案

采用的方法：实验法、调查法

第三阶段：实施及效果评估
实施过程：按计划执行研究
效果评估：分析研究成果和效果

研究内容包括：
1. 数据分析：统计分析实验数据
2. 结果验证：验证研究假设
3. 结论总结：总结研究结论和贡献

采用的方法：统计分析法、案例分析法
"""

    # 生成图像
    try:
        outputs = generator.generate(
            method_text=method_text,
            output_dir=Path("outputs/test_pipeline"),
            image_size="1024x1024",
            image_quality="standard",
            save_intermediate=True
        )

        print("\n" + "="*70)
        print("✅ FULL PIPELINE TEST SUCCESSFUL!")
        print("="*70)

        print("\n📋 Test results:")
        for file_type, file_path in outputs.items():
            print(f"   ✓ {file_type}: {file_path}")

    except Exception as e:
        print("\n" + "="*70)
        print("❌ PIPELINE TEST FAILED!")
        print("="*70)
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
        raise


if __name__ == "__main__":
    # 运行测试
    test_constrained_generator()
