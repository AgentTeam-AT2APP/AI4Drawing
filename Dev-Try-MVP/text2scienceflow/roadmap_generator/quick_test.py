#!/usr/bin/env python3
"""
Quick Test - Nanobanana Image Generation
快速测试nanobanana图像生成
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from generators.nanobanana_generator import NanobananaGenerator


def quick_test():
    """快速测试"""
    print("="*70)
    print("QUICK TEST - NANOBANANA IMAGE GENERATION")
    print("="*70)

    # 简单的测试Prompt
    test_prompt = """
Create a professional academic research roadmap diagram.

Layout: 3 stages arranged horizontally from left to right

Stage 1: "Research Theory" (light blue background)
- Research Background
- Problem Analysis
- Theoretical Foundation

Stage 2: "Research Design" (light purple background)
- Research Concept
- Research Approach

Stage 3: "Implementation & Evaluation" (light green background)
- Execution
- Effect Evaluation

Visual style:
- Academic, professional, clean appearance
- Rounded corners on boxes
- Clear arrows connecting stages from left to right
- Bottom timeline arrow spanning all stages
- Sans-serif fonts, high contrast
- Suitable for academic publication
"""

    # 初始化生成器
    try:
        generator = NanobananaGenerator()
    except Exception as e:
        print(f"\n❌ Initialization failed: {e}")
        print("\n💡 Make sure environment variables are set:")
        print("   export UNIAPI_API_KEY='your-key'")
        print("   export UNIAPI_API_URL='https://api.uniapi.com'")
        return

    # 生成图像
    try:
        print(f"\n📝 Prompt:")
        print("-" * 70)
        print(test_prompt)
        print("-" * 70)

        image_path = generator.generate_image(
            prompt=test_prompt,
            output_path=Path("outputs/quick_test.png"),
            size="1024x1024",
            quality="standard"
        )

        print("\n" + "="*70)
        print("✅ TEST SUCCESSFUL!")
        print("="*70)
        print(f"\n📸 Generated image: {image_path}")
        print(f"\n💡 Open the image to check the result:")
        print(f"   open {image_path}")

    except Exception as e:
        print("\n" + "="*70)
        print("❌ TEST FAILED!")
        print("="*70)
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    quick_test()
