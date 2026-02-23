"""
Nanobanana Image Generator - UNIAPI Integration
使用UNIAPI的gemini-nano-banana-2模型生成图像
"""

import os
import base64
import requests
from pathlib import Path
from typing import Optional


class NanobananaGenerator:
    """nanobanana图像生成器（基于UNIAPI）"""

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        model: str = "gemini-nano-banana-2"
    ):
        """
        初始化NanobananaGenerator

        Args:
            api_key: UNIAPI API Key（默认从环境变量读取）
            base_url: UNIAPI Base URL（默认从环境变量读取）
            model: 模型名称（默认：gemini-nano-banana-2）
        """
        self.api_key = api_key or os.getenv("UNIAPI_API_KEY")
        self.base_url = base_url or os.getenv("UNIAPI_API_URL")
        self.model = model

        if not self.api_key:
            raise ValueError("UNIAPI_API_KEY not found. Set env variable or pass api_key parameter.")
        if not self.base_url:
            raise ValueError("UNIAPI_API_URL not found. Set env variable or pass base_url parameter.")

        # 确保base_url格式正确
        if not self.base_url.endswith('/'):
            self.base_url += '/'

        # API endpoint
        self.endpoint = f"{self.base_url}v1/images/generations"

        print(f"✅ NanobananaGenerator initialized")
        print(f"   Model: {self.model}")
        print(f"   Endpoint: {self.endpoint}")

    def generate_image(
        self,
        prompt: str,
        output_path: Optional[Path] = None,
        size: str = "1024x1024",
        quality: str = "standard",
        n: int = 1,
        response_format: str = "b64_json"
    ) -> Path:
        """
        生成图像

        Args:
            prompt: 文生图Prompt（详细的约束性描述）
            output_path: 输出路径（默认：outputs/generated.png）
            size: 图像尺寸（1024x1024, 1792x1024, 1024x1792）
            quality: 质量（standard, hd）
            n: 生成数量（默认1）
            response_format: 返回格式（b64_json, url）

        Returns:
            生成图像的路径
        """
        print(f"\n🎨 Generating image with {self.model}...")
        print(f"   Prompt length: {len(prompt)} characters")
        print(f"   Size: {size}")
        print(f"   Quality: {quality}")

        # 构造请求
        payload = {
            "model": self.model,
            "prompt": prompt,
            "n": n,
            "size": size,
            "quality": quality,
            "response_format": response_format
        }

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        # 调用API
        try:
            print(f"\n📡 Calling API: {self.endpoint}")
            response = requests.post(
                self.endpoint,
                json=payload,
                headers=headers,
                timeout=120  # 2分钟超时（文生图可能较慢）
            )

            if response.status_code != 200:
                error_msg = f"API error: {response.status_code}"
                try:
                    error_detail = response.json()
                    error_msg += f"\n{error_detail}"
                except:
                    error_msg += f"\n{response.text}"
                raise Exception(error_msg)

            print(f"✅ API call successful!")

        except requests.exceptions.Timeout:
            raise Exception("API timeout (120s). The model might be busy, please retry.")
        except requests.exceptions.RequestException as e:
            raise Exception(f"API request failed: {e}")

        # 解析响应
        result = response.json()
        print(f"   Response keys: {list(result.keys())}")

        # 获取图像数据
        if "data" not in result or len(result["data"]) == 0:
            raise Exception(f"No image data in response: {result}")

        image_data = result["data"][0]

        # 处理输出路径
        if output_path is None:
            output_path = Path("outputs") / "generated_diagram.png"

        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        # 保存图像
        if response_format == "b64_json":
            # Base64格式
            if "b64_json" not in image_data:
                raise Exception(f"Expected 'b64_json' in response, got: {list(image_data.keys())}")

            image_base64 = image_data["b64_json"]
            image_bytes = base64.b64decode(image_base64)
            output_path.write_bytes(image_bytes)

        elif response_format == "url":
            # URL格式
            if "url" not in image_data:
                raise Exception(f"Expected 'url' in response, got: {list(image_data.keys())}")

            image_url = image_data["url"]
            print(f"   Downloading from: {image_url}")
            image_response = requests.get(image_url, timeout=60)
            output_path.write_bytes(image_response.content)

        else:
            raise ValueError(f"Unsupported response_format: {response_format}")

        # 验证文件
        file_size_kb = output_path.stat().st_size / 1024
        print(f"\n✅ Image saved successfully!")
        print(f"   Path: {output_path}")
        print(f"   Size: {file_size_kb:.1f} KB")

        return output_path


def test_nanobanana():
    """测试nanobanana生成器"""
    print("="*70)
    print("NANOBANANA GENERATOR TEST")
    print("="*70)

    # 初始化生成器
    generator = NanobananaGenerator()

    # 简单测试Prompt
    test_prompt = """
Generate a professional academic research roadmap diagram.

Layout: Horizontal flow diagram (left to right)
- 3 stages arranged horizontally
- Each stage has a title and multiple items
- Items are stacked vertically within each stage
- Arrows connect stages from left to right
- Bottom timeline arrow spanning all stages

Stage 1: Research Theory
- Background Research
- Problem Analysis
- Theoretical Foundation

Stage 2: Research Design
- Research Concept
- Research Approach

Stage 3: Implementation & Evaluation
- Execution
- Effect Evaluation

Style: Academic, professional, clean
Colors: Light blue (#e3f2fd), Light purple (#f3e5f5), Light green (#e8f5e9)
Visual: Rounded corners, subtle shadows, clear typography
"""

    # 生成图像
    try:
        image_path = generator.generate_image(
            prompt=test_prompt,
            output_path=Path("outputs/test_nanobanana.png"),
            size="1024x1024",
            quality="standard"
        )

        print("\n" + "="*70)
        print("✅ TEST SUCCESSFUL!")
        print("="*70)
        print(f"\nGenerated image: {image_path}")

    except Exception as e:
        print("\n" + "="*70)
        print("❌ TEST FAILED!")
        print("="*70)
        print(f"\nError: {e}")
        raise


if __name__ == "__main__":
    # 运行测试
    test_nanobanana()
