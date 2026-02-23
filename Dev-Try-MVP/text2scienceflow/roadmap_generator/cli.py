#!/usr/bin/env python
"""
Command-line interface for RoadmapGenerator.

Usage:
    python -m cli generate --text method.txt --output outputs/ --formats svg png pdf
    python -m cli visualize --roadmap roadmap.json --output outputs/
    python -m cli generate-image --text method.txt --output outputs/ --size 1792x1024 --quality hd
"""

import argparse
import os
import sys
import json
from pathlib import Path

from roadmap_generator import RoadmapGenerator
from extractors.schemas import Roadmap
from constrained_image_generator import ConstrainedImageGenerator


def generate_command(args):
    """Execute generate command."""

    # Read method text
    text_path = Path(args.text)
    if not text_path.exists():
        print(f"❌ Error: Input file not found: {text_path}")
        sys.exit(1)

    method_text = text_path.read_text(encoding="utf-8")

    # Get API credentials
    api_key = args.api_key or os.getenv("UNIAPI_API_KEY")
    base_url = args.base_url or os.getenv("UNIAPI_API_URL")

    if not api_key or not base_url:
        print("❌ Error: API credentials missing")
        print("   Set UNIAPI_API_KEY and UNIAPI_API_URL environment variables")
        print("   Or use --api-key and --base-url options")
        sys.exit(1)

    # Load example data if provided
    example_data = []
    if args.example:
        example_path = Path(args.example)
        if example_path.exists():
            example_data = [json.loads(example_path.read_text(encoding="utf-8"))]

    # Create generator
    generator = RoadmapGenerator(
        api_key=api_key,
        base_url=base_url,
        model=args.model
    )

    # Generate roadmap
    try:
        outputs = generator.generate(
            method_text=method_text,
            output_dir=Path(args.output),
            example_data=example_data,
            formats=args.formats,
            base_name=args.name
        )

        print(f"\n🎉 Success! Generated {len(outputs)} file(s):")
        for fmt, path in outputs.items():
            print(f"   - {path}")

    except Exception as e:
        print(f"\n❌ Generation failed: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


def visualize_command(args):
    """Execute visualize command (from existing roadmap JSON)."""

    # Read roadmap JSON
    roadmap_path = Path(args.roadmap)
    if not roadmap_path.exists():
        print(f"❌ Error: Roadmap file not found: {roadmap_path}")
        sys.exit(1)

    roadmap_data = json.loads(roadmap_path.read_text(encoding="utf-8"))
    roadmap = Roadmap(**roadmap_data)

    # Create generator (no API needed for visualization)
    generator = RoadmapGenerator(api_key="dummy", base_url="dummy")

    # Generate visualizations
    try:
        outputs = generator.generate_from_roadmap(
            roadmap=roadmap,
            output_dir=Path(args.output),
            formats=args.formats,
            base_name=args.name
        )

        print(f"\n🎉 Success! Generated {len(outputs)} file(s):")
        for fmt, path in outputs.items():
            print(f"   - {path}")

    except Exception as e:
        print(f"\n❌ Visualization failed: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


def generate_image_command(args):
    """Execute generate-image command (nanobanana generation)."""

    # Read method text
    text_path = Path(args.text)
    if not text_path.exists():
        print(f"❌ Error: Input file not found: {text_path}")
        sys.exit(1)

    method_text = text_path.read_text(encoding="utf-8")

    # Get API credentials
    api_key = args.api_key or os.getenv("UNIAPI_API_KEY")
    base_url = args.base_url or os.getenv("UNIAPI_API_URL")

    if not api_key or not base_url:
        print("❌ Error: API credentials missing")
        print("   Set UNIAPI_API_KEY and UNIAPI_API_URL environment variables")
        print("   Or use --api-key and --base-url options")
        sys.exit(1)

    # Load example data if provided
    example_data = []
    if args.example:
        example_path = Path(args.example)
        if example_path.exists():
            example_data = [json.loads(example_path.read_text(encoding="utf-8"))]

    # Create image generator
    generator = ConstrainedImageGenerator(
        api_key=api_key,
        base_url=base_url,
        extraction_model=args.model,
        image_model=args.image_model,
        style=args.style
    )

    # Generate image
    try:
        outputs = generator.generate(
            method_text=method_text,
            output_dir=Path(args.output),
            example_data=example_data,
            image_size=args.size,
            image_quality=args.quality,
            save_intermediate=not args.no_intermediate
        )

        print(f"\n🎉 Success! Generated {len(outputs)} file(s):")
        for fmt, path in outputs.items():
            size_kb = path.stat().st_size / 1024
            print(f"   - {path} ({size_kb:.1f} KB)")

    except Exception as e:
        print(f"\n❌ Image generation failed: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="RoadmapGenerator - Generate academic research roadmaps",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate SVG/PNG/PDF from method text
  python -m cli generate --text method.txt --output outputs/

  # Generate image with nanobanana (AI generation)
  python -m cli generate-image --text method.txt --output outputs/ --quality hd

  # Visualize existing roadmap
  python -m cli visualize --roadmap roadmap.json --output outputs/

  # Generate with specific formats
  python -m cli generate --text method.txt --formats svg png --name my_roadmap

Environment Variables:
  UNIAPI_API_KEY   LLM API key
  UNIAPI_API_URL   LLM API base URL
"""
    )

    subparsers = parser.add_subparsers(dest="command", help="Command to execute")

    # Generate command
    generate_parser = subparsers.add_parser(
        "generate",
        help="Generate roadmap from method text"
    )
    generate_parser.add_argument(
        "--text", "-t",
        required=True,
        help="Input method text file path"
    )
    generate_parser.add_argument(
        "--output", "-o",
        default="outputs",
        help="Output directory (default: outputs)"
    )
    generate_parser.add_argument(
        "--formats", "-f",
        nargs="+",
        default=["svg", "png", "pdf"],
        choices=["svg", "png", "pdf", "json"],
        help="Output formats (default: svg png pdf)"
    )
    generate_parser.add_argument(
        "--name", "-n",
        default="roadmap",
        help="Base filename (default: roadmap)"
    )
    generate_parser.add_argument(
        "--example", "-e",
        help="Example JSON file for few-shot learning"
    )
    generate_parser.add_argument(
        "--model", "-m",
        default="gpt-5.1",
        help="LLM model name (default: gpt-5.1)"
    )
    generate_parser.add_argument(
        "--api-key",
        help="LLM API key (or set UNIAPI_API_KEY)"
    )
    generate_parser.add_argument(
        "--base-url",
        help="LLM API base URL (or set UNIAPI_API_URL)"
    )
    generate_parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Verbose output with stack traces"
    )

    # Generate-image command (nanobanana)
    image_parser = subparsers.add_parser(
        "generate-image",
        help="Generate roadmap image with nanobanana (AI image generation)"
    )
    image_parser.add_argument(
        "--text", "-t",
        required=True,
        help="Input method text file path"
    )
    image_parser.add_argument(
        "--output", "-o",
        default="outputs",
        help="Output directory (default: outputs)"
    )
    image_parser.add_argument(
        "--size", "-s",
        default="1792x1024",
        choices=["1024x1024", "1792x1024", "1024x1792"],
        help="Image size (default: 1792x1024)"
    )
    image_parser.add_argument(
        "--quality", "-q",
        default="hd",
        choices=["standard", "hd"],
        help="Image quality (default: hd)"
    )
    image_parser.add_argument(
        "--style",
        default="academic",
        choices=["academic", "business", "hand_drawn"],
        help="Visual style (default: academic)"
    )
    image_parser.add_argument(
        "--example", "-e",
        help="Example JSON file for few-shot learning"
    )
    image_parser.add_argument(
        "--model", "-m",
        default="gpt-5.1",
        help="LLM extraction model (default: gpt-5.1)"
    )
    image_parser.add_argument(
        "--image-model",
        default="gemini-nano-banana-2",
        help="Image generation model (default: gemini-nano-banana-2)"
    )
    image_parser.add_argument(
        "--no-intermediate",
        action="store_true",
        help="Don't save intermediate files (JSON, prompt)"
    )
    image_parser.add_argument(
        "--api-key",
        help="API key (or set UNIAPI_API_KEY)"
    )
    image_parser.add_argument(
        "--base-url",
        help="API base URL (or set UNIAPI_API_URL)"
    )
    image_parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Verbose output with stack traces"
    )

    # Visualize command
    visualize_parser = subparsers.add_parser(
        "visualize",
        help="Visualize existing roadmap JSON"
    )
    visualize_parser.add_argument(
        "--roadmap", "-r",
        required=True,
        help="Roadmap JSON file path"
    )
    visualize_parser.add_argument(
        "--output", "-o",
        default="outputs",
        help="Output directory (default: outputs)"
    )
    visualize_parser.add_argument(
        "--formats", "-f",
        nargs="+",
        default=["svg", "png", "pdf"],
        choices=["svg", "png", "pdf"],
        help="Output formats (default: svg png pdf)"
    )
    visualize_parser.add_argument(
        "--name", "-n",
        default="roadmap",
        help="Base filename (default: roadmap)"
    )
    visualize_parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Verbose output with stack traces"
    )

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    if args.command == "generate":
        generate_command(args)
    elif args.command == "generate-image":
        generate_image_command(args)
    elif args.command == "visualize":
        visualize_command(args)


if __name__ == "__main__":
    main()
