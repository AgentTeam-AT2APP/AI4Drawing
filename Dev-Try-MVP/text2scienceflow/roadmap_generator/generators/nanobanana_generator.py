"""
Nanobanana Image Generator - UNIAPI Integration
使用UNIAPI的gemini-nano-banana-2模型生成图像
"""

import os
import base64
from pathlib import Path
from typing import Optional

from uniapi_curl_client import (
    UniAPICurlClient,
    normalize_api_base_url,
    use_curl_fallback,
)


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
        # self.api_key = api_key or os.getenv("UNIAPI_API_KEY")
        # self.base_url = base_url or os.getenv("UNIAPI_API_URL")
        self.api_key = api_key or os.getenv("DOUBAO_API_KEY")
        self.base_url = base_url or os.getenv("DOUBAO_API_URL")
        self.model = model
        self.use_curl = use_curl_fallback()

        if not self.api_key:
            raise ValueError("DOUBAO_API_KEY not found. Set env variable or pass api_key parameter.")
        if not self.base_url:
            raise ValueError("DOUBAO_API_URL not found. Set env variable or pass base_url parameter.")

        self.base_url = normalize_api_base_url(self.base_url)
        self.endpoint = f"{self.base_url}/images/generations"
        self.curl_client = UniAPICurlClient(api_key=self.api_key, base_url=self.base_url)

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

        # 调用API
        try:
            if self.use_curl:
                print(f"\n📡 Calling API via curl: {self.endpoint}")
                try:
                    result = self.curl_client.images_generations(
                        model=self.model,
                        prompt=prompt,
                        n=n,
                        size=size,
                        quality=quality,
                        response_format=response_format,
                    )
                except Exception as e:
                    msg = str(e)
                    # Some providers do not accept response_format for image generation.
                    if "unknown_parameter" in msg and "response_format" in msg:
                        print("   response_format not supported by provider, retrying without it...")
                        result = self.curl_client.images_generations(
                            model=self.model,
                            prompt=prompt,
                            n=n,
                            size=size,
                            quality=quality,
                            response_format=None,
                        )
                    else:
                        raise
            else:
                import requests

                # 构造请求
                payload = {
                    "model": self.model,
                    "prompt": prompt,
                    "n": n,
                    "size": size,
                    "quality": quality,
                    "response_format": response_format,
                }
                headers = {
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                }

                print(f"\n📡 Calling API: {self.endpoint}")
                response = requests.post(
                    self.endpoint,
                    json=payload,
                    headers=headers,
                    timeout=120,  # 2分钟超时（文生图可能较慢）
                )

                if response.status_code != 200:
                    try:
                        error_detail = response.json()
                    except Exception:
                        error_detail = {"raw_text": response.text}

                    if (
                        response.status_code == 400
                        and isinstance(error_detail, dict)
                        and isinstance(error_detail.get("error"), dict)
                        and error_detail["error"].get("code") == "unknown_parameter"
                        and error_detail["error"].get("param") == "response_format"
                    ):
                        print("   response_format not supported by provider, retrying without it...")
                        payload.pop("response_format", None)
                        response = requests.post(
                            self.endpoint,
                            json=payload,
                            headers=headers,
                            timeout=120,
                        )
                        if response.status_code != 200:
                            raise Exception(
                                f"API error: {response.status_code}\n{response.text}"
                            )
                    else:
                        raise Exception(f"API error: {response.status_code}\n{error_detail}")

                result = response.json()

            print("✅ API call successful!")
        except Exception as e:
            raise Exception(f"API request failed: {e}")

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
            if "b64_json" in image_data:
                image_base64 = image_data["b64_json"]
                image_bytes = base64.b64decode(image_base64)
                output_path.write_bytes(image_bytes)
            elif "url" in image_data:
                image_url = image_data["url"]
                print(f"   Provider returned URL, downloading from: {image_url}")
                if self.use_curl:
                    import subprocess
                    proc = subprocess.run(["curl", "-sS", "-L", image_url], capture_output=True, check=False)
                    if proc.returncode != 0:
                        raise Exception(proc.stderr.decode("utf-8", errors="replace"))
                    output_path.write_bytes(proc.stdout)
                else:
                    import requests
                    image_response = requests.get(image_url, timeout=60)
                    output_path.write_bytes(image_response.content)
            else:
                raise Exception(f"Expected 'b64_json' or 'url' in response, got: {list(image_data.keys())}")

        elif response_format == "url":
            # URL格式（不推荐；会额外下载）
            if "url" in image_data:
                image_url = image_data["url"]
                print(f"   Downloading from: {image_url}")
                if self.use_curl:
                    import subprocess
                    proc = subprocess.run(["curl", "-sS", "-L", image_url], capture_output=True, check=False)
                    if proc.returncode != 0:
                        raise Exception(proc.stderr.decode("utf-8", errors="replace"))
                    output_path.write_bytes(proc.stdout)
                else:
                    import requests
                    image_response = requests.get(image_url, timeout=60)
                    output_path.write_bytes(image_response.content)
            elif "b64_json" in image_data:
                print("   Provider returned b64_json, decoding directly.")
                image_base64 = image_data["b64_json"]
                image_bytes = base64.b64decode(image_base64)
                output_path.write_bytes(image_bytes)
            else:
                raise Exception(f"Expected 'url' or 'b64_json' in response, got: {list(image_data.keys())}")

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
