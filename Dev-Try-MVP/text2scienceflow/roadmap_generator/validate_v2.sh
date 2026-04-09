#!/bin/bash

set -e

echo "🔍 验证 RoadmapGenerator v2.0 重构（原文件新增）"
echo "================================================"

# 1. 检查文件是否存在
echo -e "\n[1/5] 检查文件..."
files=(
  "extractors/schemas.py"
  "extractors/prompts.py"
  "extractors/structured_extractor.py"
  "style/style_processor.py"
  "prompt_builder.py"
)

for file in "${files[@]}"; do
  if [ -f "$file" ]; then
    echo "  ✅ $file"
  else
    echo "  ❌ $file 不存在"
    exit 1
  fi
done

# 2. 检查关键类/函数是否存在
echo -e "\n[2/5] 检查关键类..."
if grep -q "class FlexibleRoadmap" extractors/schemas.py; then
  echo "  ✅ FlexibleRoadmap 存在"
else
  echo "  ❌ FlexibleRoadmap 不存在"
  exit 1
fi

if grep -q "def build_flexible_prompt" extractors/prompts.py; then
  echo "  ✅ build_flexible_prompt 存在"
else
  echo "  ❌ build_flexible_prompt 不存在"
  exit 1
fi

if grep -q "def extract_flexible" extractors/structured_extractor.py; then
  echo "  ✅ extract_flexible 存在"
else
  echo "  ❌ extract_flexible 不存在"
  exit 1
fi

if grep -q "class FlexiblePromptBuilder" prompt_builder.py; then
  echo "  ✅ FlexiblePromptBuilder 存在"
else
  echo "  ❌ FlexiblePromptBuilder 不存在"
  exit 1
fi

# 3. 运行单元测试
echo -e "\n[3/5] 运行单元测试..."
pytest tests/test_flexible_*.py -v

# 4. 检查是否保留旧三栏 Prompt（向后兼容）
echo -e "\n[4/5] 检查Prompt..."
if grep -q "必须有左中右三栏" extractors/prompts.py; then
  echo "  ⚠️  旧的Prompt仍存在（向后兼容）"
fi
if grep -q "忠实性" extractors/prompts.py; then
  echo "  ✅ 新的灵活Prompt存在"
else
  echo "  ❌ 新的灵活Prompt不存在"
  exit 1
fi

# 5. 端到端测试（需要 API）
echo -e "\n[5/5] 端到端测试..."
if [ -z "$DOUBAO_API_KEY" ] || [ -z "$DOUBAO_API_URL" ]; then
  echo "  ⚠️  未设置 DOUBAO_API_KEY / DOUBAO_API_URL，跳过端到端测试"
else
  pytest tests/test_end_to_end_v2.py -v -s
fi

echo -e "\n================================================"
echo "✅ 所有验证通过！v2.0 重构成功"
