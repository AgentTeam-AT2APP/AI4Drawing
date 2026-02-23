#!/usr/bin/env python3
"""
Test Full Pipeline - Real research roadmap generation
测试完整Pipeline - 真实研究路线图生成
"""

import os
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from constrained_image_generator import ConstrainedImageGenerator


def test_full_pipeline():
    """测试完整Pipeline"""
    print("="*70)
    print("FULL PIPELINE TEST - REAL RESEARCH ROADMAP")
    print("="*70)

    # 获取环境变量
    api_key = os.getenv("UNIAPI_API_KEY")
    base_url = os.getenv("UNIAPI_API_URL")

    if not api_key or not base_url:
        print("\n❌ Environment variables not found!")
        print("   Please set: UNIAPI_API_KEY, UNIAPI_API_URL")
        return

    print(f"\n✅ Using UNIAPI")
    print(f"   Base URL: {base_url}")

    # 初始化生成器
    generator = ConstrainedImageGenerator(
        api_key=api_key,
        base_url=base_url,
        extraction_model="gpt-5.1",
        image_model="gemini-nano-banana-2",
        style="academic"
    )

    # 真实研究文本
    method_text = """
本研究采用三阶段技术路线，系统研究AI在教育领域的应用效果。

第一阶段：研究理论构成
研究背景：当前AI技术在教育领域的应用呈现快速增长态势
问题剖析：识别AI教育应用中的关键问题
研究基础：梳理教育心理学、学习科学、人工智能等相关理论基础

核心研究内容：
- 文献综述：系统梳理国内外AI教育应用的相关研究
- 理论模型构建：基于建构主义学习理论构建AI教育应用的理论框架
- 研究假设提出：提出AI技术对学习效果影响的假设

采用方法：文献研究法、理论分析法、德尔菲法

第二阶段：研究设计与实验
研究设想：设计对照实验验证AI技术对学习效果的影响
研究思路：采用准实验设计，选取实验组和对照组进行对比研究

实验设计包括：
- 变量设定：自变量为AI技术介入程度，因变量为学习效果
- 样本选择：选取500名中学生作为研究对象
- 过程控制：严格控制实验条件，确保内部效度

数据采集方案：
- 前测后测设计：实验前后分别测试学生的知识水平
- 过程性数据：记录学生的学习行为数据、交互数据
- 质性数据：通过访谈和观察收集教师和学生的主观体验

采用方法：准实验法、问卷调查法、访谈法

第三阶段：数据分析与效果评估
数据分析：运用SPSS进行统计分析，验证研究假设
结果验证：通过多种分析方法交叉验证研究结果的可靠性
效果评估：从学习效果、教学效率、师生满意度等多维度评估

深度分析包括：
- 量化分析：t检验、方差分析等统计方法验证AI技术的有效性
- 质性分析：扎根理论分析访谈和观察数据
- 综合评估：整合量化和质性数据，全面评价AI技术的教育应用价值

采用方法：统计分析法、质性研究法、混合研究法
"""

    # 生成路线图
    try:
        outputs = generator.generate(
            method_text=method_text,
            output_dir=Path("outputs/full_pipeline_test"),
            image_size="1792x1024",  # 横向宽幅
            image_quality="hd",  # 高清
            save_intermediate=True
        )

        print("\n" + "="*70)
        print("✅ FULL PIPELINE TEST SUCCESSFUL!")
        print("="*70)

        print("\n📦 Generated files:")
        for file_type, file_path in outputs.items():
            file_size = file_path.stat().st_size / 1024
            print(f"   {file_type.upper():8s}: {file_path} ({file_size:.1f} KB)")

        print("\n💡 Open the image:")
        print(f"   open {outputs['image']}")

    except Exception as e:
        print("\n" + "="*70)
        print("❌ PIPELINE TEST FAILED!")
        print("="*70)
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    test_full_pipeline()
