#!/usr/bin/env python
"""
Command-line interface for RoadmapGenerator (AI image generation only).

Usage:
    python -m cli generate-image --text method.txt --output outputs/ --size 1792x1024 --quality hd
"""

import argparse
import os
import sys
import json
from pathlib import Path

from extractors.text_extractor import TextExtractor
from extractors.structured_extractor import StructuredExtractor
from prompt_builder import FlexiblePromptBuilder, TextOnlyPromptBuilder
from style.style_processor import StyleProcessor
from style.style_image_analyzer import StyleImageAnalyzer
from generators.nanobanana_generator import NanobananaGenerator
from structured_text_rewriter import StructuredTextRewriter


def generate_image_command(args):
    """Execute generate-image command (nanobanana generation)."""

    # Input file (txt/pdf/docx)
    text_path = Path(args.text)
    if not text_path.exists():
        print(f"❌ Error: Input file not found: {text_path}")
        sys.exit(1)

    # Get API credentials
    api_key = args.api_key or os.getenv("UNIAPI_API_KEY")
    base_url = args.base_url or os.getenv("UNIAPI_API_URL")

    if not api_key or not base_url:
        print("❌ Error: API credentials missing")
        print("   Set UNIAPI_API_KEY and UNIAPI_API_URL environment variables")
        print("   Or use --api-key and --base-url options")
        sys.exit(1)

    # Default to curl fallback for stability unless explicitly disabled
    os.environ.setdefault("UNIAPI_USE_CURL", "1")

    # Load example data if provided
    example_data = []
    if args.example:
        example_path = Path(args.example)
        if example_path.exists():
            example_data = [json.loads(example_path.read_text(encoding="utf-8"))]

    try:
        output_dir = Path(args.output)
        output_dir.mkdir(parents=True, exist_ok=True)

        # Step 1: text extraction
        method_text = TextExtractor.extract(text_path)

        roadmap = None
        structured_text = None

        if args.text_only:
            rewriter = StructuredTextRewriter(
                api_key=api_key,
                base_url=base_url,
                model=args.model,
            )
            structured_text = rewriter.rewrite_multi(
                method_text=method_text,
                levels=args.rewrite_levels,
                chunk_size=args.rewrite_chunk_size,
                overlap=args.rewrite_overlap,
                group_size=args.rewrite_group_size,
            )
        else:
            # Step 2: flexible extraction
            extractor = StructuredExtractor(
                api_key=api_key,
                base_url=base_url,
                model=args.model,
            )
            roadmap = extractor.extract_flexible(method_text, example_data or [])

        # Step 3: style
        style_reference_path = None
        if args.style_image:
            style_image_path = Path(args.style_image)
            if not style_image_path.exists():
                raise FileNotFoundError(f"Style image not found: {style_image_path}")
            if args.style_desc:
                print("⚠️  Detected --style-image, ignoring --style-desc.")

            analyzer = StyleImageAnalyzer(
                api_key=api_key,
                base_url=base_url,
                model=args.model,
            )
            analysis = analyzer.analyze(style_image_path)
            image_block = StyleProcessor.format_style_from_dimensions(
                analysis.get("dimensions", {}),
                source_name=style_image_path.name,
                summary=analysis.get("summary", ""),
            )
            preset_block = StyleProcessor.get_predefined_style(args.style)
            style_desc = StyleProcessor.merge_style_blocks(preset_block, image_block)
            style_reference_path = output_dir / "style_reference.txt"
        else:
            style_desc = StyleProcessor.process_style(
                user_description=args.style_desc,
                default_style=args.style,
            )

        # Step 4: prompt build
        if args.text_only:
            builder = TextOnlyPromptBuilder()
            prompt = builder.build_prompt(structured_text or "", style_desc)
        else:
            builder = FlexiblePromptBuilder()
            prompt = builder.build_prompt(roadmap, style_desc)

        outputs = {}

        # Save intermediate files
        if not args.no_intermediate:
            if roadmap is not None:
                json_path = output_dir / "roadmap_structure.json"
                json_path.write_text(roadmap.model_dump_json(indent=2), encoding="utf-8")
                outputs["json"] = json_path

            if structured_text is not None:
                text_path = output_dir / "structured_text.txt"
                text_path.write_text(structured_text, encoding="utf-8")
                outputs["structured_text"] = text_path

            if style_reference_path:
                style_reference_path.write_text(image_block, encoding="utf-8")
                outputs["style_reference"] = style_reference_path

            style_path = output_dir / "style_description.txt"
            style_path.write_text(style_desc, encoding="utf-8")
            outputs["style"] = style_path

            prompt_path = output_dir / "generation_prompt.txt"
            prompt_path.write_text(prompt, encoding="utf-8")
            outputs["prompt"] = prompt_path

        # Step 5: image generation
        image_generator = NanobananaGenerator(
            api_key=api_key,
            base_url=base_url,
            model=args.image_model,
        )
        image_path = image_generator.generate_image(
            prompt=prompt,
            output_path=output_dir / "generated_diagram.png",
            size=args.size,
            quality=args.quality,
            response_format="b64_json",
        )
        outputs["image"] = image_path

        print(f"\n🎉 Success! Generated {len(outputs)} file(s):")
        for _, path in outputs.items():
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
        description="RoadmapGenerator - Generate academic research roadmaps (AI image generation)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate image with nanobanana (AI generation)
  python -m cli generate-image --text method.txt --output outputs/ --quality hd

Environment Variables:
  UNIAPI_API_KEY   LLM API key
  UNIAPI_API_URL   LLM API base URL
"""
    )

    subparsers = parser.add_subparsers(dest="command", help="Command to execute")

    # Generate-image command (nanobanana)
    image_parser = subparsers.add_parser(
        "generate-image",
        help="Generate roadmap image with nanobanana (AI image generation)"
    )
    image_parser.add_argument(
        "--text", "-t",
        required=True,
        help="Input file path (txt/pdf/docx)"
    )
    image_parser.add_argument(
        "--output", "-o",
        default="outputs_v2",
        help="Output directory (default: outputs_v2)"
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
        default="engineering_report",
        choices=["engineering_report", "academic", "business", "hand_drawn"],
        help="Preset style (default: engineering_report)"
    )
    image_parser.add_argument(
        "--style-desc",
        default="",
        help="User custom style description (optional)"
    )
    image_parser.add_argument(
        "--style-image",
        help="Style reference image path (png/jpg/jpeg)"
    )
    image_parser.add_argument(
        "--no-text-only",
        action="store_false",
        dest="text_only",
        help="Disable text-only rewrite (use JSON extraction)"
    )
    image_parser.set_defaults(text_only=True)
    image_parser.add_argument(
        "--rewrite-levels",
        type=int,
        default=3,
        help="Rewrite levels for text-only (1/2/3, default: 3)"
    )
    image_parser.add_argument(
        "--rewrite-chunk-size",
        type=int,
        default=6000,
        help="Chunk size for text-only rewrite (default: 6000 chars)"
    )
    image_parser.add_argument(
        "--rewrite-overlap",
        type=int,
        default=400,
        help="Chunk overlap for text-only rewrite (default: 400 chars)"
    )
    image_parser.add_argument(
        "--rewrite-group-size",
        type=int,
        default=3,
        help="Chunk group size for chapter summaries (default: 3)"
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

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    if args.command == "generate-image":
        generate_image_command(args)


if __name__ == "__main__":
    main()
