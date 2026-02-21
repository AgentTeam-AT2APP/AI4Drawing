# RoadmapGen - Complex Academic Research Roadmap Generator

## Overview

RoadmapGen converts method text from academic papers into structured, professional technical roadmaps with:

- **Three-column layout**: Stages → Research Content → Methods
- **Dashed box groupings**: Logical grouping of research components
- **Color-coded stages**: Visual differentiation of research phases
- **Multi-format export**: SVG, PNG, PPT, draw.io

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
python -m roadmap_generator.cli \
  --method_text path/to/method_text.txt \
  --output_dir outputs/my_roadmap
```

## Architecture

1. **Structured Extraction** (Phase 1): LLM-powered extraction of hierarchical research structure
2. **Template-Driven Layout** (Phase 2): Three-column vertical template with adaptive sizing
3. **SVG Rendering** (Phase 3): Code-generated base + optional LLM beautification
4. **Multi-Format Export** (Phase 4): SVG → PNG/PPT/draw.io conversion

## Project Structure

```
roadmap_generator/
├── extractors/         # LLM-based structure extraction
│   ├── structured_extractor.py
│   ├── schemas.py      # Pydantic data models
│   ├── prompts.py      # Prompt engineering
│   └── validators.py   # Validation logic
├── templates/          # Layout templates
│   ├── base_template.py
│   ├── three_column_vertical.py
│   └── examples/       # Few-shot learning examples
├── renderers/          # SVG/visual rendering
│   ├── svg_renderer.py
│   └── utils.py        # Text wrapping, arrow paths
├── tests/              # Unit and integration tests
├── pipeline.py         # Main orchestration
└── cli.py              # Command-line interface
```

## License

MIT
