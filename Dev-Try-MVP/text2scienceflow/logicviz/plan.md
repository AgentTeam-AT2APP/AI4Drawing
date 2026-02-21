# 复杂技术路线图生成系统 - 可执行开发清单

> **项目**: RoadmapGen
> **更新日期**: 2026-02-21
> **完成度**: 0 / 167 任务 (0%)

---

## 📋 Day 1: 环境准备 + 数据准备

### ✅ 任务清单 (0/15 完成)

#### 1.1 创建项目结构

- [ ] 创建主目录 `roadmap_generator/`
- [ ] 创建 `roadmap_generator/__init__.py`
- [ ] 创建 `roadmap_generator/pipeline.py`
- [ ] 创建 `roadmap_generator/cli.py`
- [ ] 创建子目录 `roadmap_generator/extractors/`
- [ ] 创建 `extractors/__init__.py`
- [ ] 创建 `extractors/structured_extractor.py`（空文件）
- [ ] 创建 `extractors/validators.py`（空文件）
- [ ] 创建 `extractors/prompts.py`（空文件）
- [ ] 创建 `extractors/schemas.py`（空文件）
- [ ] 创建子目录 `roadmap_generator/templates/`
- [ ] 创建 `templates/__init__.py`
- [ ] 创建 `templates/base_template.py`（空文件）
- [ ] 创建 `templates/three_column_vertical.py`（空文件）
- [ ] 创建子目录 `templates/examples/`

**完成标志**: 运行 `ls -R roadmap_generator/` 能看到所有文件

---

#### 1.2 创建渲染器和测试目录

- [ ] 创建子目录 `roadmap_generator/renderers/`
- [ ] 创建 `renderers/__init__.py`
- [ ] 创建 `renderers/svg_renderer.py`（空文件）
- [ ] 创建 `renderers/utils.py`（空文件）
- [ ] 创建子目录 `roadmap_generator/tests/`
- [ ] 创建 `tests/__init__.py`
- [ ] 创建 `tests/test_extractor.py`（空文件）
- [ ] 创建 `tests/test_template.py`（空文件）
- [ ] 创建 `tests/test_renderer.py`（空文件）

**完成标志**: 目录结构与计划一致

---

#### 1.3 创建配置文件

- [ ] 创建 `requirements.txt` 并写入依赖：
  ```
  openai>=1.12.0
  lxml>=4.9.0
  cairosvg>=2.7.0
  python-pptx>=0.6.21
  pillow>=10.0.0
  pydantic>=2.5.0
  pytest>=7.4.0
  ```
- [ ] 创建 `README.md` 并写入项目说明
- [ ] 创建 `.gitignore` 并添加常见忽略项（`__pycache__/`, `*.pyc`, `outputs/`）
- [ ] 运行 `pip install -r requirements.txt` 安装依赖
- [ ] 验证依赖：运行 `python -c "import openai, lxml, pydantic; print('OK')"`

**完成标志**: 所有依赖安装成功，验证脚本输出 OK

---

#### 1.4 准备示例数据 - 提取文本

- [ ] 打开 `examplePic/0.jpeg` 查看内容
- [ ] 识别图中所有文字（阶段、模块、箭头标签）
- [ ] 在 `examples/clearagent_research_method.txt` 中整理成完整文本（目标 2000+ 字）
- [ ] 文本包含：研究背景、核心概念、方法步骤、验证方案
- [ ] 检查文本长度 `wc -w examples/clearagent_research_method.txt`

**完成标志**: 文本文件存在且 ≥ 2000 字

---

#### 1.5 准备示例数据 - 手工标注 JSON (Stage 1)

创建 `templates/examples/example_0.json`：

- [ ] 定义 JSON 根结构（title, roadmap_type, stages, stage_connections）
- [ ] 添加 Stage 1（绪论/理论框架梳理）：
  - [ ] 设置 id="S1", title="逻辑框架理论梳理", color="#e3f2fd"
  - [ ] 添加 left_column（基本思路 - 理论框架与定基础）
  - [ ] 添加 center_column.groups[0]（逻辑机理框架剖析 + 跨国内外理论 + 课题研究）
  - [ ] 添加 right_column（文献研究法、调查研究法）

**完成标志**: Stage 1 结构完整

---

#### 1.6 准备示例数据 - 手工标注 JSON (Stage 2-3)

- [ ] 添加 Stage 2（模型/案例构建）：
  - [ ] 设置基本信息（id, title, color）
  - [ ] 添加三栏内容
  - [ ] 添加 internal_flow（组内箭头）
- [ ] 添加 Stage 3（实验迭代）：
  - [ ] 设置基本信息
  - [ ] 添加三栏内容
- [ ] 添加 stage_connections（S1→S2, S2→S3）

**完成标志**: JSON 有 ≥ 3 个完整 stages

---

#### 1.7 验证示例数据

- [ ] 运行 JSON 语法检查：`python -m json.tool templates/examples/example_0.json`
- [ ] 检查所有 stage 的 id 唯一
- [ ] 检查所有 color 格式正确（`#xxxxxx`）
- [ ] 检查所有 internal_flow 的索引有效
- [ ] 检查所有 stage_connections 的 from/to 有效

**完成标志**: JSON 通过所有检查

---

## 📋 Day 2: Schema 定义 + Prompt 工程

### ✅ 任务清单 (0/24 完成)

#### 2.1 定义 Pydantic Schema - 基础类

打开 `extractors/schemas.py`：

- [ ] 导入依赖：`from pydantic import BaseModel, Field`
- [ ] 定义 `RoadmapItem` 类：
  - [ ] 添加 `label: str` 字段（min_length=1, max_length=200）
  - [ ] 添加 `description: Optional[str]` 字段
- [ ] 定义 `InternalFlow` 类：
  - [ ] 添加 `from_: int` 字段（使用 alias="from"）
  - [ ] 添加 `to: int` 字段
- [ ] 保存文件

**完成标志**: 文件无语法错误，可以 import

---

#### 2.2 定义 Pydantic Schema - 栏位类

继续在 `extractors/schemas.py`：

- [ ] 定义 `ColumnItems` 类：
  - [ ] 添加 `title: str` 字段
  - [ ] 添加 `items: List[RoadmapItem]` 字段
- [ ] 定义 `CenterGroup` 类：
  - [ ] 添加 `id: str` 字段
  - [ ] 添加 `title: Optional[str]` 字段
  - [ ] 添加 `items: List[RoadmapItem]` 字段
  - [ ] 添加 `internal_flow: List[InternalFlow]` 字段（默认 []）
- [ ] 定义 `CenterColumn` 类：
  - [ ] 添加 `title: str` 字段
  - [ ] 添加 `groups: List[CenterGroup]` 字段

**完成标志**: 可以实例化这些类

---

#### 2.3 定义 Pydantic Schema - Stage 类

继续在 `extractors/schemas.py`：

- [ ] 定义 `CrossColumnConnection` 类：
  - [ ] 添加 `from_: str` 字段（alias="from"）
  - [ ] 添加 `to: str` 字段
- [ ] 定义 `Stage` 类：
  - [ ] 添加 `id: str` 字段
  - [ ] 添加 `title: str` 字段
  - [ ] 添加 `color: str` 字段（pattern=r"^#[0-9a-fA-F]{6}$"）
  - [ ] 添加 `position: int` 字段
  - [ ] 添加 `left_column: ColumnItems` 字段
  - [ ] 添加 `center_column: CenterColumn` 字段
  - [ ] 添加 `right_column: ColumnItems` 字段
  - [ ] 添加 `cross_column_connections: List[CrossColumnConnection]` 字段（默认 []）

**完成标志**: Stage 类定义完整

---

#### 2.4 定义 Pydantic Schema - Roadmap 类

继续在 `extractors/schemas.py`：

- [ ] 定义 `StageConnection` 类：
  - [ ] 添加 `from_: str` 字段（alias="from"）
  - [ ] 添加 `to: str` 字段
  - [ ] 添加 `type: str` 字段（默认 "vertical"）
- [ ] 定义 `Roadmap` 类：
  - [ ] 添加 `title: str` 字段
  - [ ] 添加 `roadmap_type: str` 字段（默认 "academic_research"）
  - [ ] 添加 `stages: List[Stage]` 字段
  - [ ] 添加 `stage_connections: List[StageConnection]` 字段（默认 []）

**完成标志**: 完整的 schema 定义完成

---

#### 2.5 测试 Schema - 验证示例数据

创建 `tests/test_schema.py`：

- [ ] 导入 `Roadmap` 类
- [ ] 写测试函数 `test_load_example_0()`：
  - [ ] 读取 `templates/examples/example_0.json`
  - [ ] 用 `Roadmap(**data)` 解析
  - [ ] 断言 `len(roadmap.stages) >= 3`
  - [ ] 断言所有 stage 的 color 格式正确
- [ ] 运行测试：`pytest tests/test_schema.py -v`

**完成标志**: 测试通过 ✅

---

#### 2.6 编写 Prompt - 构建函数框架

打开 `extractors/prompts.py`：

- [ ] 导入依赖：`import json`
- [ ] 定义函数签名：`def build_extraction_prompt(method_text: str, examples: List[dict]) -> str:`
- [ ] 添加 docstring 说明函数用途
- [ ] 返回空字符串（占位）

**完成标志**: 函数可以调用

---

#### 2.7 编写 Prompt - Few-shot Examples 部分

继续在 `prompts.py` 的 `build_extraction_prompt` 函数：

- [ ] 限制 examples 数量为 2 个：`examples[:2]`
- [ ] 格式化 examples 为字符串：
  ```python
  example_str = "\n\n".join([
      f"Example {i+1}:\n{json.dumps(ex, indent=2, ensure_ascii=False)}"
      for i, ex in enumerate(examples[:2])
  ])
  ```
- [ ] 测试：打印 `example_str` 确认格式正确

**完成标志**: Examples 格式化正确

---

#### 2.8 编写 Prompt - Schema 说明部分

继续在 `prompts.py`：

- [ ] 写 OUTPUT JSON SCHEMA 说明（参考 plan.md）
- [ ] 包含完整的嵌套结构示例
- [ ] 添加字段说明注释
- [ ] 确保格式清晰易读

**完成标志**: Schema 说明完整

---

#### 2.9 编写 Prompt - Rules 部分

继续在 `prompts.py`：

- [ ] 添加 CRITICAL RULES:
  - [ ] 规则 1: 识别 4-7 个大阶段
  - [ ] 规则 2: 每个阶段必须有左中右三栏
  - [ ] 规则 3: 中栏要有虚线框分组
  - [ ] 规则 4: 不同阶段用不同颜色（列出颜色代码）
  - [ ] 规则 5: internal_flow 用索引
  - [ ] 规则 6: 输出 ONLY JSON
- [ ] 格式化为清晰的编号列表

**完成标志**: Rules 完整且清晰

---

#### 2.10 编写 Prompt - 组装完整 Prompt

继续在 `prompts.py`：

- [ ] 组装 prompt 各部分：
  - [ ] 开头说明
  - [ ] OUTPUT JSON SCHEMA
  - [ ] CRITICAL RULES
  - [ ] REFERENCE EXAMPLES: {example_str}
  - [ ] METHOD TEXT: {method_text[:10000]}
  - [ ] Output JSON:
- [ ] 返回完整 prompt
- [ ] 测试：打印 prompt 确认格式

**完成标志**: Prompt 完整且格式正确

---

#### 2.11 测试 Prompt - 生成示例

创建测试脚本 `tests/test_prompt.py`：

- [ ] 导入 `build_extraction_prompt`
- [ ] 读取 `examples/clearagent_research_method.txt`
- [ ] 读取 `templates/examples/example_0.json` 作为示例
- [ ] 调用 `build_extraction_prompt(text, [example])`
- [ ] 打印生成的 prompt
- [ ] 检查 prompt 长度（应该 < 15000 字符）

**完成标志**: Prompt 生成成功

---

## 📋 Day 3: 结构化抽取器实现

### ✅ 任务清单 (0/28 完成)

#### 3.1 抽取器 - 类定义

打开 `extractors/structured_extractor.py`：

- [ ] 导入依赖：
  - [ ] `import json`
  - [ ] `from openai import OpenAI`
  - [ ] `from .schemas import Roadmap`
  - [ ] `from .prompts import build_extraction_prompt`
- [ ] 定义类 `StructuredExtractor`
- [ ] 定义 `__init__(self, api_key, base_url, model="gpt-4o")`：
  - [ ] 保存 `self.client = OpenAI(...)`
  - [ ] 保存 `self.model`

**完成标志**: 类可以实例化

---

#### 3.2 抽取器 - extract 方法框架

继续在 `StructuredExtractor` 类：

- [ ] 定义 `extract(self, method_text: str, examples: List[dict]) -> Roadmap:`
- [ ] 添加 docstring
- [ ] 添加步骤注释：
  ```python
  # 1. 构建 prompt
  # 2. 调用 LLM
  # 3. 解析 JSON
  # 4. 验证 schema
  # 5. 后处理验证
  ```
- [ ] 返回 None（占位）

**完成标志**: 方法框架完成

---

#### 3.3 抽取器 - Step 1: 构建 Prompt

在 `extract` 方法中实现 Step 1：

- [ ] 调用 `prompt = build_extraction_prompt(method_text, examples)`
- [ ] 添加日志：`print("[1/5] 构建 Prompt...")`
- [ ] 测试：临时打印 prompt 长度

**完成标志**: Prompt 构建正确

---

#### 3.4 抽取器 - Step 2: 调用 LLM

在 `extract` 方法中实现 Step 2：

- [ ] 添加日志：`print("[2/5] 调用 LLM...")`
- [ ] 调用 `self.client.chat.completions.create()`：
  - [ ] 参数 `model=self.model`
  - [ ] 参数 `messages=[{"role": "user", "content": prompt}]`
  - [ ] 参数 `max_tokens=5000`
  - [ ] 参数 `temperature=0.2`
  - [ ] 参数 `response_format={"type": "json_object"}`
- [ ] 保存 response

**完成标志**: LLM 调用成功

---

#### 3.5 抽取器 - Step 3: 解析 JSON

在 `extract` 方法中实现 Step 3：

- [ ] 添加日志：`print("[3/5] 解析 JSON...")`
- [ ] 提取内容：`content = response.choices[0].message.content`
- [ ] 解析 JSON：`roadmap_dict = json.loads(content)`
- [ ] 添加错误处理（try-except）
- [ ] 错误时打印 content 并抛出异常

**完成标志**: JSON 解析成功

---

#### 3.6 抽取器 - Step 4: 验证 Schema

在 `extract` 方法中实现 Step 4：

- [ ] 添加日志：`print("[4/5] 验证 Schema...")`
- [ ] 调用 `roadmap = Roadmap(**roadmap_dict)`
- [ ] 添加错误处理（ValidationError）
- [ ] 错误时打印详细信息

**完成标志**: Schema 验证通过

---

#### 3.7 抽取器 - Step 5: 后处理验证（框架）

在 `extract` 方法中实现 Step 5：

- [ ] 添加日志：`print("[5/5] 后处理验证...")`
- [ ] 调用 `roadmap = self._validate_and_fix(roadmap, method_text)`
- [ ] 返回 `roadmap`

**完成标志**: 返回完整的 Roadmap 对象

---

#### 3.8 抽取器 - 验证修复方法框架

在 `StructuredExtractor` 类中定义 `_validate_and_fix` 方法：

- [ ] 定义签名：`def _validate_and_fix(self, roadmap: Roadmap, text: str) -> Roadmap:`
- [ ] 添加 docstring："验证和修复（类似 edges 验证）"
- [ ] 添加步骤注释：
  ```python
  # 1. 验证每个 stage 至少有 1 个 group
  # 2. 验证 stage_connections
  # 3. 验证 internal_flow
  ```
- [ ] 返回 roadmap（占位）

**完成标志**: 方法框架完成

---

#### 3.9 抽取器 - 验证修复：检查 Groups

在 `_validate_and_fix` 方法中实现验证 1：

- [ ] 遍历 `roadmap.stages`
- [ ] 检查 `len(stage.center_column.groups) == 0`
- [ ] 如果为空，添加默认 group：
  ```python
  stage.center_column.groups.append(
      CenterGroup(
          id=f"{stage.id}_G1",
          items=[RoadmapItem(label="待补充内容")]
      )
  )
  ```
- [ ] 打印警告信息

**完成标志**: Groups 验证完成

---

#### 3.10 抽取器 - 验证修复：检查 Connections

在 `_validate_and_fix` 方法中实现验证 2：

- [ ] 获取所有 stage ids：`stage_ids = {s.id for s in roadmap.stages}`
- [ ] 过滤有效的 stage_connections
- [ ] 如果所有 connections 都无效：
  - [ ] 生成默认的顺序连接（S1→S2→S3...）
  - [ ] 打印信息："生成默认阶段连接"
- [ ] 更新 `roadmap.stage_connections`

**完成标志**: Connections 验证完成

---

#### 3.11 测试抽取器 - 准备测试

创建 `tests/test_extractor.py`：

- [ ] 导入 `StructuredExtractor`
- [ ] 导入 `Roadmap`
- [ ] 导入 `json`, `os`
- [ ] 定义测试函数 `test_extract_example_0()`

**完成标志**: 测试文件创建

---

#### 3.12 测试抽取器 - 实现测试

在 `test_extract_example_0()` 中：

- [ ] 读取 API key 和 base_url（环境变量）
- [ ] 跳过测试如果没有 API key：`@pytest.mark.skipif(...)`
- [ ] 实例化 `StructuredExtractor(api_key, base_url)`
- [ ] 读取 `examples/clearagent_research_method.txt`
- [ ] 读取 `templates/examples/example_0.json` 作为示例
- [ ] 调用 `roadmap = extractor.extract(text, [example])`
- [ ] 断言 `len(roadmap.stages) >= 3`
- [ ] 断言所有 stage 都有 groups

**完成标志**: 测试实现完成

---

#### 3.13 测试抽取器 - 运行测试

- [ ] 设置环境变量：`export OPENAI_API_KEY=...`
- [ ] 设置环境变量：`export OPENAI_BASE_URL=...`
- [ ] 运行测试：`pytest tests/test_extractor.py -v -s`
- [ ] 检查输出：LLM 返回的 JSON
- [ ] 检查 roadmap 结构是否合理

**完成标志**: 测试通过 ✅

---

#### 3.14 优化抽取器 - 错误处理

回到 `structured_extractor.py`：

- [ ] 在 LLM 调用处添加 try-except
- [ ] 捕获 `OpenAI` 相关错误
- [ ] 打印详细错误信息
- [ ] 在 JSON 解析处添加错误处理
- [ ] 保存失败的 response 到文件（调试用）

**完成标志**: 错误处理完善

---

## 📋 Day 4: 三栏布局模板（Part 1）

### ✅ 任务清单 (0/26 完成)

#### 4.1 基础模板 - 类定义

打开 `templates/base_template.py`：

- [ ] 导入依赖：`from abc import ABC, abstractmethod`
- [ ] 导入类型：`from typing import Dict, Any`
- [ ] 导入 `Roadmap` schema
- [ ] 定义抽象类：`class BaseTemplate(ABC):`
- [ ] 添加类变量：`canvas_width = 1200`
- [ ] 添加类变量：`canvas_height = 1600`

**完成标志**: 基类定义完成

---

#### 4.2 基础模板 - 抽象方法

继续在 `BaseTemplate` 类：

- [ ] 定义抽象方法：`@abstractmethod def compute_layout(self, roadmap: Roadmap) -> Dict[str, Any]:`
- [ ] 添加 docstring："计算布局，返回 layout dict"
- [ ] pass（不实现）
- [ ] 定义辅助方法：`def _pixels_to_inches(self, pixels: float) -> float:`
  - [ ] 返回 `pixels / 96`  # 96 DPI

**完成标志**: 抽象方法定义完成

---

#### 4.3 三栏模板 - 类定义和配置

打开 `templates/three_column_vertical.py`：

- [ ] 导入 `BaseTemplate`
- [ ] 导入 `Roadmap, Stage, CenterColumn` 等
- [ ] 定义类：`class ThreeColumnVerticalTemplate(BaseTemplate):`
- [ ] 添加栏位配置：
  - [ ] `left_column_width = 200`
  - [ ] `center_column_width = 700`
  - [ ] `right_column_width = 250`
  - [ ] `column_gap = 25`
- [ ] 添加阶段配置：
  - [ ] `stage_base_height = 200`
  - [ ] `stage_gap = 30`

**完成标志**: 类配置完成

---

#### 4.4 三栏模板 - compute_layout 框架

在 `ThreeColumnVerticalTemplate` 类中：

- [ ] 定义 `compute_layout(self, roadmap: Roadmap) -> dict:`
- [ ] 初始化 layout dict：
  ```python
  layout = {
      "canvas": {"width": self.canvas_width, "height": 0},
      "stages": []
  }
  ```
- [ ] 添加循环框架：
  ```python
  current_y = 50
  for stage in roadmap.stages:
      # 待实现
      pass
  ```
- [ ] 更新 `layout["canvas"]["height"]`
- [ ] 返回 layout

**完成标志**: 方法框架完成

---

#### 4.5 三栏模板 - _layout_stage 方法定义

在 `ThreeColumnVerticalTemplate` 类中：

- [ ] 定义 `def _layout_stage(self, stage: Stage, y_start: int) -> dict:`
- [ ] 添加 docstring："布局单个阶段"
- [ ] 计算三栏 x 坐标：
  - [ ] `left_x = 50`
  - [ ] `center_x = left_x + self.left_column_width + self.column_gap`
  - [ ] `right_x = center_x + self.center_column_width + self.column_gap`
- [ ] 返回空 dict（占位）

**完成标志**: 方法定义完成

---

#### 4.6 三栏模板 - 计算阶段高度

在 `_layout_stage` 方法中：

- [ ] 调用 `center_height = self._calc_center_height(stage.center_column)`
- [ ] 计算 `left_height = len(stage.left_column.items) * 60 + 40`
- [ ] 计算 `right_height = len(stage.right_column.items) * 60 + 40`
- [ ] 取最大值：`stage_height = max(center_height, left_height, right_height) + 100`

**完成标志**: 高度计算完成

---

#### 4.7 三栏模板 - 构建 stage layout dict

在 `_layout_stage` 方法中：

- [ ] 构建返回 dict：
  ```python
  return {
      "id": stage.id,
      "title": stage.title,
      "color": stage.color,
      "bbox": {
          "x": 0,
          "y": y_start,
          "width": self.canvas_width,
          "height": stage_height
      },
      "left_column": ...,
      "center_column": ...,
      "right_column": ...,
      "height": stage_height
  }
  ```
- [ ] 先用 None 占位三栏

**完成标志**: dict 结构完成

---

#### 4.8 三栏模板 - _layout_simple_column 方法

在 `ThreeColumnVerticalTemplate` 类中定义简单栏布局：

- [ ] 定义 `def _layout_simple_column(self, column: ColumnItems, x: int, y: int, width: int) -> dict:`
- [ ] 初始化：`items_layout = []`, `current_y = y`
- [ ] 遍历 `column.items`：
  - [ ] 添加 item layout：
    ```python
    items_layout.append({
        "label": item.label,
        "bbox": {
            "x": x,
            "y": current_y,
            "width": width,
            "height": 50
        }
    })
    ```
  - [ ] 更新 `current_y += 60`
- [ ] 返回 `{"title": column.title, "items": items_layout}`

**完成标志**: 简单栏布局完成

---

#### 4.9 三栏模板 - 调用左右栏布局

回到 `_layout_stage` 方法：

- [ ] 调用 `left_column = self._layout_simple_column(stage.left_column, left_x, y_start + 70, self.left_column_width)`
- [ ] 调用 `right_column = self._layout_simple_column(stage.right_column, right_x, y_start + 70, self.right_column_width)`
- [ ] 填入 return dict

**完成标志**: 左右栏布局完成

---

#### 4.10 三栏模板 - _calc_center_height 方法

在 `ThreeColumnVerticalTemplate` 类中：

- [ ] 定义 `def _calc_center_height(self, center: CenterColumn) -> int:`
- [ ] 初始化 `total = 0`
- [ ] 遍历 `center.groups`：
  - [ ] `total += len(group.items) * 50 + 40 + 20`  # items + padding + gap
- [ ] 返回 total

**完成标志**: 高度计算方法完成

---

## 📋 Day 5: 三栏布局模板（Part 2）

### ✅ 任务清单 (0/22 完成)

#### 5.1 三栏模板 - _layout_center_column 框架

在 `ThreeColumnVerticalTemplate` 类中：

- [ ] 定义 `def _layout_center_column(self, center: CenterColumn, x: int, y: int, width: int) -> dict:`
- [ ] 添加 docstring："布局中栏（虚线框分组）"
- [ ] 初始化：`groups_layout = []`, `current_y = y`
- [ ] 添加循环框架：
  ```python
  for group in center.groups:
      # 待实现
      pass
  ```
- [ ] 返回 `{"title": center.title, "groups": groups_layout}`

**完成标志**: 方法框架完成

---

#### 5.2 三栏模板 - 计算 group 高度

在 `_layout_center_column` 的循环中：

- [ ] 计算 `item_count = len(group.items)`
- [ ] 计算 `group_height = item_count * 50 + 40`

**完成标志**: 高度计算正确

---

#### 5.3 三栏模板 - 构建虚线框 dict

在 `_layout_center_column` 的循环中：

- [ ] 创建 dashed_box dict：
  ```python
  dashed_box = {
      "x": x,
      "y": current_y,
      "width": width,
      "height": group_height,
      "style": "dashed",
      "stroke": "#999",
      "stroke_width": 2,
      "fill": "none",
      "rx": 8
  }
  ```

**完成标志**: 虚线框 dict 正确

---

#### 5.4 三栏模板 - 布局 group 内的 items

在 `_layout_center_column` 的循环中：

- [ ] 初始化：`items_layout = []`, `item_y = current_y + 20`
- [ ] 遍历 `group.items`：
  - [ ] 添加 item layout：
    ```python
    items_layout.append({
        "label": item.label,
        "description": item.description,
        "bbox": {
            "x": x + 20,
            "y": item_y,
            "width": width - 40,
            "height": 40
        }
    })
    ```
  - [ ] 更新 `item_y += 50`

**完成标志**: Items 布局正确

---

#### 5.5 三栏模板 - 组装 group layout

在 `_layout_center_column` 的循环中：

- [ ] 创建 group_layout dict：
  ```python
  groups_layout.append({
      "id": group.id,
      "dashed_box": dashed_box,
      "items": items_layout,
      "internal_flow": group.internal_flow
  })
  ```
- [ ] 更新 `current_y += group_height + 20`

**完成标志**: Group layout 完成

---

#### 5.6 三栏模板 - 调用中栏布局

回到 `_layout_stage` 方法：

- [ ] 调用 `center_column = self._layout_center_column(stage.center_column, center_x, y_start + 70, self.center_column_width)`
- [ ] 填入 return dict

**完成标志**: 中栏布局完成

---

#### 5.7 三栏模板 - 完成 compute_layout 循环

回到 `compute_layout` 方法：

- [ ] 在循环中调用：`stage_layout = self._layout_stage(stage, current_y)`
- [ ] 添加到 layout：`layout["stages"].append(stage_layout)`
- [ ] 更新 `current_y += stage_layout["height"] + self.stage_gap`

**完成标志**: 布局循环完成

---

#### 5.8 测试模板 - 创建测试

创建 `tests/test_template.py`：

- [ ] 导入 `ThreeColumnVerticalTemplate`
- [ ] 导入 `Roadmap`
- [ ] 定义测试函数 `test_three_column_layout()`
- [ ] 读取 `templates/examples/example_0.json`
- [ ] 解析为 `Roadmap` 对象
- [ ] 实例化模板：`template = ThreeColumnVerticalTemplate()`
- [ ] 调用 `layout = template.compute_layout(roadmap)`

**完成标志**: 测试函数定义完成

---

#### 5.9 测试模板 - 验证布局

在 `test_three_column_layout()` 中添加断言：

- [ ] 断言 `layout["canvas"]["width"] == 1200`
- [ ] 断言 `layout["canvas"]["height"] > 0`
- [ ] 断言 `len(layout["stages"]) == len(roadmap.stages)`
- [ ] 断言每个 stage_layout 都有 "left_column", "center_column", "right_column"
- [ ] 断言每个 center_column 都有 "groups"

**完成标志**: 断言完成

---

#### 5.10 测试模板 - 运行测试

- [ ] 运行测试：`pytest tests/test_template.py -v`
- [ ] 检查输出：确认布局计算正确
- [ ] 保存 layout 到文件（调试用）：
  ```python
  Path("outputs/test_layout.json").write_text(
      json.dumps(layout, indent=2, ensure_ascii=False)
  )
  ```
- [ ] 检查坐标是否合理

**完成标志**: 测试通过 ✅

---

#### 5.11 调试布局 - 检查坐标溢出

- [ ] 检查所有 bbox 的 x + width 是否 ≤ canvas_width
- [ ] 检查所有 bbox 的 y + height 是否 ≤ canvas_height
- [ ] 如果溢出，调整相关参数（column_width, item_height 等）

**完成标志**: 无坐标溢出

---

#### 5.12 调试布局 - 检查重叠

- [ ] 检查同一 stage 内的 items 是否重叠
- [ ] 检查不同 stage 之间是否有间距
- [ ] 如果有重叠，调整 gap 参数

**完成标志**: 无重叠

---

## 📋 Day 6: SVG 渲染器

### ✅ 任务清单 (0/35 完成)

#### 6.1 渲染工具 - wrap_text 函数

打开 `renderers/utils.py`：

- [ ] 导入 `from typing import List`
- [ ] 定义函数：`def wrap_text(text: str, max_width_px: int, font_size: int = 14) -> List[str]:`
- [ ] 添加 docstring："文字自动换行（中英文混合）"
- [ ] 计算 `max_chars = int(max_width_px / 10)`  # 保守估计
- [ ] 如果 `len(text) <= max_chars`，返回 `[text]`
- [ ] 实现简单切分逻辑（按空格）
- [ ] 返回 lines

**完成标志**: 换行函数完成

---

#### 6.2 渲染工具 - compute_arrow_path 函数框架

继续在 `renderers/utils.py`：

- [ ] 定义函数：`def compute_arrow_path(from_bbox: dict, to_bbox: dict, arrow_type: str = "horizontal") -> str:`
- [ ] 添加 docstring："计算箭头 SVG path"
- [ ] 添加 if 分支：`if arrow_type == "horizontal":`
- [ ] 添加 elif 分支：`elif arrow_type == "vertical":`
- [ ] 添加 else 分支（直线）

**完成标志**: 函数框架完成

---

#### 6.3 渲染工具 - 横向箭头

在 `compute_arrow_path` 的 `horizontal` 分支：

- [ ] 计算起点：
  - [ ] `x1 = from_bbox["x"] + from_bbox["width"]`
  - [ ] `y1 = from_bbox["y"] + from_bbox["height"] / 2`
- [ ] 计算终点：
  - [ ] `x2 = to_bbox["x"]`
  - [ ] `y2 = to_bbox["y"] + to_bbox["height"] / 2`
- [ ] 计算控制点：`mid_x = (x1 + x2) / 2`
- [ ] 返回贝塞尔曲线：`f"M {x1},{y1} C {mid_x},{y1} {mid_x},{y2} {x2},{y2}"`

**完成标志**: 横向箭头完成

---

#### 6.4 渲染工具 - 纵向箭头

在 `compute_arrow_path` 的 `vertical` 分支：

- [ ] 计算起点：
  - [ ] `x1 = from_bbox["x"] + from_bbox["width"] / 2`
  - [ ] `y1 = from_bbox["y"] + from_bbox["height"]`
- [ ] 计算终点：
  - [ ] `x2 = to_bbox["x"] + to_bbox["width"] / 2`
  - [ ] `y2 = to_bbox["y"]`
- [ ] 计算控制点：`mid_y = (y1 + y2) / 2`
- [ ] 返回贝塞尔曲线：`f"M {x1},{y1} C {x1},{mid_y} {x2},{mid_y} {x2},{y2}"`

**完成标志**: 纵向箭头完成

---

#### 6.5 SVG 渲染器 - 类定义

打开 `renderers/svg_renderer.py`：

- [ ] 导入 `from typing import List`
- [ ] 导入 `Roadmap, Stage` schemas
- [ ] 导入 `wrap_text, compute_arrow_path` utils
- [ ] 定义类：`class SVGRenderer:`
- [ ] 添加 `__init__(self):`（暂时不需要参数）

**完成标志**: 类定义完成

---

#### 6.6 SVG 渲染器 - render 方法框架

在 `SVGRenderer` 类中：

- [ ] 定义 `def render(self, layout: dict, roadmap: Roadmap) -> str:`
- [ ] 添加 docstring："渲染为 SVG"
- [ ] 初始化 `svg_parts = []`
- [ ] 添加开头：
  ```python
  svg_parts.append(
      f'<svg width="{layout["canvas"]["width"]}" '
      f'height="{layout["canvas"]["height"]}" '
      f'xmlns="http://www.w3.org/2000/svg">'
  )
  ```
- [ ] 调用 `svg_parts.append(self._render_defs())`
- [ ] 添加循环框架（渲染每个 stage）
- [ ] 添加结尾：`svg_parts.append('</svg>')`
- [ ] 返回 `'\n'.join(svg_parts)`

**完成标志**: render 方法框架完成

---

#### 6.7 SVG 渲染器 - _render_defs 方法

在 `SVGRenderer` 类中：

- [ ] 定义 `def _render_defs(self) -> str:`
- [ ] 返回箭头 marker 定义：
  ```xml
  <defs>
    <marker id="arrowhead" markerWidth="10" markerHeight="7"
            refX="9" refY="3.5" orient="auto">
      <polygon points="0 0, 10 3.5, 0 7" fill="#666" />
    </marker>
  </defs>
  ```

**完成标志**: defs 完成

---

#### 6.8 SVG 渲染器 - _render_stage 方法框架

在 `SVGRenderer` 类中：

- [ ] 定义 `def _render_stage(self, stage_layout: dict, stage_data: Stage) -> List[str]:`
- [ ] 添加 docstring："渲染单个阶段"
- [ ] 初始化 `parts = []`
- [ ] 添加步骤注释：
  ```python
  # 1. 背景色
  # 2. 标题栏
  # 3. 三栏内容
  # 4. 箭头
  ```
- [ ] 返回 parts

**完成标志**: 方法框架完成

---

#### 6.9 SVG 渲染器 - 渲染背景色

在 `_render_stage` 的 Step 1：

- [ ] 添加矩形：
  ```python
  parts.append(
      f'<rect x="0" y="{stage_layout["bbox"]["y"]}" '
      f'width="{stage_layout["bbox"]["width"]}" '
      f'height="{stage_layout["height"]}" '
      f'fill="{stage_data.color}" opacity="0.3" />'
  )
  ```

**完成标志**: 背景色完成

---

#### 6.10 SVG 渲染器 - 渲染标题栏

在 `_render_stage` 的 Step 2：

- [ ] 添加标题栏矩形（圆角）
- [ ] 添加标题文字（居中）：
  ```python
  parts.append(
      f'<text x="{canvas_width / 2}" y="{...}" '
      f'font-size="18" font-weight="bold" text-anchor="middle" '
      f'fill="#333">{stage_data.title}</text>'
  )
  ```

**完成标志**: 标题栏完成

---

#### 6.11 SVG 渲染器 - _render_center_column 框架

在 `SVGRenderer` 类中：

- [ ] 定义 `def _render_center_column(self, center_layout: dict) -> List[str]:`
- [ ] 初始化 `parts = []`
- [ ] 遍历 `center_layout["groups"]`
- [ ] 返回 parts

**完成标志**: 方法框架完成

---

#### 6.12 SVG 渲染器 - 渲染虚线框

在 `_render_center_column` 的循环中：

- [ ] 获取 `box = group_layout["dashed_box"]`
- [ ] 添加虚线框矩形：
  ```python
  parts.append(
      f'<rect x="{box["x"]}" y="{box["y"]}" '
      f'width="{box["width"]}" height="{box["height"]}" '
      f'fill="{box["fill"]}" stroke="{box["stroke"]}" '
      f'stroke-width="{box["stroke_width"]}" '
      f'stroke-dasharray="5,5" rx="{box["rx"]}" />'
  )
  ```

**完成标志**: 虚线框渲染完成

---

#### 6.13 SVG 渲染器 - _render_item_box 方法

在 `SVGRenderer` 类中定义：

- [ ] `def _render_item_box(self, item_layout: dict) -> List[str]:`
- [ ] 初始化 `parts = []`
- [ ] 获取 `bbox = item_layout["bbox"]`
- [ ] 添加模块矩形框（白色，圆角）
- [ ] 调用 `wrapped_lines = wrap_text(item_layout["label"], bbox["width"] - 10)`
- [ ] 遍历 lines 渲染文字（居中，多行）
- [ ] 返回 parts

**完成标志**: Item box 渲染完成

---

#### 6.14 SVG 渲染器 - 调用 _render_item_box

在 `_render_center_column` 的循环中：

- [ ] 遍历 `group_layout["items"]`
- [ ] 调用 `parts.extend(self._render_item_box(item_layout))`

**完成标志**: Items 渲染完成

---

#### 6.15 SVG 渲染器 - _render_simple_column 方法

在 `SVGRenderer` 类中定义简单栏渲染：

- [ ] `def _render_simple_column(self, column_layout: dict) -> List[str]:`
- [ ] 遍历 `column_layout["items"]`
- [ ] 为每个 item 渲染矩形框 + 文字
- [ ] 返回 parts

**完成标志**: 简单栏渲染完成

---

#### 6.16 SVG 渲染器 - 调用三栏渲染

在 `_render_stage` 的 Step 3：

- [ ] 调用 `parts.extend(self._render_simple_column(stage_layout["left_column"]))`
- [ ] 调用 `parts.extend(self._render_center_column(stage_layout["center_column"]))`
- [ ] 调用 `parts.extend(self._render_simple_column(stage_layout["right_column"]))`

**完成标志**: 三栏渲染完成

---

#### 6.17 SVG 渲染器 - 完成 render 循环

回到 `render` 方法：

- [ ] 在循环中调用：
  ```python
  for stage_layout, stage_data in zip(layout["stages"], roadmap.stages):
      svg_parts.extend(self._render_stage(stage_layout, stage_data))
  ```

**完成标志**: 渲染循环完成

---

#### 6.18 测试渲染器 - 创建测试

创建 `tests/test_renderer.py`：

- [ ] 导入所有需要的类
- [ ] 定义 `test_render_svg()`
- [ ] 读取 example_0.json
- [ ] 创建模板并计算 layout
- [ ] 创建渲染器并渲染 SVG

**完成标志**: 测试函数完成

---

#### 6.19 测试渲染器 - 验证 SVG

在 `test_render_svg()` 中：

- [ ] 保存 SVG 到文件：`Path("outputs/test_roadmap.svg").write_text(svg)`
- [ ] 验证 SVG 语法：
  ```python
  from lxml import etree
  etree.fromstring(svg.encode())
  ```
- [ ] 运行测试：`pytest tests/test_renderer.py -v`

**完成标志**: 测试通过 ✅

---

#### 6.20 测试渲染器 - 可视化检查

- [ ] 在浏览器中打开 `outputs/test_roadmap.svg`
- [ ] 检查：三栏布局是否正确
- [ ] 检查：虚线框是否显示
- [ ] 检查：彩色背景是否显示
- [ ] 检查：文字是否可读

**完成标志**: 视觉效果正确

---

## 📋 Day 7: 集成 + 端到端测试

### ✅ 任务清单 (0/22 完成)

#### 7.1 Pipeline - 导入依赖

打开 `roadmap_generator/pipeline.py`：

- [ ] 导入 `Path`
- [ ] 导入 `StructuredExtractor`
- [ ] 导入 `ThreeColumnVerticalTemplate`
- [ ] 导入 `SVGRenderer`
- [ ] 导入 `Roadmap`

**完成标志**: 依赖导入完成

---

#### 7.2 Pipeline - 类定义

在 `pipeline.py` 中：

- [ ] 定义类：`class RoadmapPipeline:`
- [ ] 定义 `__init__(self, api_key: str, base_url: str):`
  - [ ] 创建 `self.extractor = StructuredExtractor(api_key, base_url)`
  - [ ] 创建 `self.template = ThreeColumnVerticalTemplate()`
  - [ ] 创建 `self.renderer = SVGRenderer()`

**完成标志**: Pipeline 类定义完成

---

#### 7.3 Pipeline - generate 方法框架

在 `RoadmapPipeline` 类中：

- [ ] 定义 `def generate(self, method_text: str, output_dir: Path, examples: List[dict] = None) -> dict:`
- [ ] 添加 docstring
- [ ] 创建输出目录：`output_dir.mkdir(parents=True, exist_ok=True)`
- [ ] 添加步骤框架（3 个 phases）
- [ ] 返回 dict（包含所有输出路径）

**完成标志**: 方法框架完成

---

#### 7.4 Pipeline - Phase 1: 结构化抽取

在 `generate` 方法的 Phase 1：

- [ ] 打印日志：`print("[1/3] 结构化抽取...")`
- [ ] 调用 `roadmap = self.extractor.extract(method_text, examples or [])`
- [ ] 保存到文件：`roadmap_path = output_dir / "roadmap.json"`
- [ ] 写入 JSON：`roadmap_path.write_text(roadmap.model_dump_json(indent=2, by_alias=True))`
- [ ] 打印：`print(f"  ✅ 保存到: {roadmap_path}")`

**完成标志**: Phase 1 完成

---

#### 7.5 Pipeline - Phase 2: 布局计算

在 `generate` 方法的 Phase 2：

- [ ] 打印日志：`print("[2/3] 布局计算...")`
- [ ] 调用 `layout = self.template.compute_layout(roadmap)`
- [ ] 保存到文件：`layout_path = output_dir / "layout.json"`
- [ ] 写入 JSON
- [ ] 打印：`print(f"  ✅ 保存到: {layout_path}")`

**完成标志**: Phase 2 完成

---

#### 7.6 Pipeline - Phase 3: SVG 渲染

在 `generate` 方法的 Phase 3：

- [ ] 打印日志：`print("[3/3] SVG 渲染...")`
- [ ] 调用 `svg = self.renderer.render(layout, roadmap)`
- [ ] 保存到文件：`svg_path = output_dir / "roadmap.svg"`
- [ ] 写入 SVG
- [ ] 打印：`print(f"  ✅ 保存到: {svg_path}")`

**完成标志**: Phase 3 完成

---

#### 7.7 Pipeline - 返回结果

在 `generate` 方法末尾：

- [ ] 返回 dict：
  ```python
  return {
      "roadmap": roadmap_path,
      "layout": layout_path,
      "svg": svg_path
  }
  ```

**完成标志**: Pipeline 完成

---

#### 7.8 CLI - 导入依赖

打开 `roadmap_generator/cli.py`：

- [ ] 导入 `argparse`
- [ ] 导入 `Path`
- [ ] 导入 `os`
- [ ] 导入 `RoadmapPipeline`

**完成标志**: 导入完成

---

#### 7.9 CLI - main 函数框架

在 `cli.py` 中：

- [ ] 定义 `def main():`
- [ ] 创建 parser：`parser = argparse.ArgumentParser(description="...")`
- [ ] 添加参数：`--method_text` (required)
- [ ] 添加参数：`--output_dir` (default="outputs")
- [ ] 添加参数：`--api_key`
- [ ] 添加参数：`--base_url`
- [ ] 解析参数：`args = parser.parse_args()`

**完成标志**: 参数解析完成

---

#### 7.10 CLI - 运行 Pipeline

在 `main()` 函数中：

- [ ] 读取文本：`method_text = Path(args.method_text).read_text(encoding="utf-8")`
- [ ] 获取 API 配置：
  - [ ] `api_key = args.api_key or os.getenv("OPENAI_API_KEY")`
  - [ ] `base_url = args.base_url or os.getenv("OPENAI_BASE_URL")`
- [ ] 创建 pipeline：`pipeline = RoadmapPipeline(api_key, base_url)`
- [ ] 调用 `results = pipeline.generate(method_text, args.output_dir)`
- [ ] 打印结果路径

**完成标志**: CLI 完成

---

#### 7.11 CLI - 添加 main guard

在 `cli.py` 末尾：

- [ ] 添加：
  ```python
  if __name__ == "__main__":
      main()
  ```

**完成标志**: CLI 可执行

---

#### 7.12 端到端测试 - 准备测试数据

- [ ] 确认 `examples/clearagent_research_method.txt` 存在
- [ ] 确认 `templates/examples/example_0.json` 存在
- [ ] 设置环境变量：`export OPENAI_API_KEY=...`
- [ ] 设置环境变量：`export OPENAI_BASE_URL=...`

**完成标志**: 测试数据准备完成

---

#### 7.13 端到端测试 - 运行 CLI

- [ ] 运行命令：
  ```bash
  python -m roadmap_generator.cli \
    --method_text examples/clearagent_research_method.txt \
    --output_dir outputs/clearagent_mvp
  ```
- [ ] 观察输出日志
- [ ] 等待完成（可能需要 10-30 秒）

**完成标志**: CLI 运行成功

---

#### 7.14 端到端测试 - 检查输出文件

- [ ] 检查 `outputs/clearagent_mvp/roadmap.json` 存在
- [ ] 检查 roadmap.json 有 ≥ 3 个 stages
- [ ] 检查 `outputs/clearagent_mvp/layout.json` 存在
- [ ] 检查 layout.json 坐标合理
- [ ] 检查 `outputs/clearagent_mvp/roadmap.svg` 存在
- [ ] 打开 SVG 确认可视化

**完成标志**: 所有文件生成正确

---

#### 7.15 端到端测试 - 质量评估

- [ ] 对比 `outputs/clearagent_mvp/roadmap.svg` 和 `examplePic/0.jpeg`
- [ ] 评估布局相似度（目标 ≥ 70%）：
  - [ ] 三栏结构 ✓
  - [ ] 虚线框分组 ✓
  - [ ] 彩色阶段背景 ✓
  - [ ] 模块数量合理 ✓
- [ ] 记录改进点

**完成标志**: 质量达到 MVP 标准

---

#### 7.16 边界测试 - 短文本

- [ ] 创建短文本文件（< 500 字）
- [ ] 运行 CLI
- [ ] 检查是否正常生成（可能只有 2-3 stages）

**完成标志**: 短文本测试通过

---

#### 7.17 边界测试 - 长文本

- [ ] 创建长文本文件（> 5000 字）
- [ ] 运行 CLI
- [ ] 检查是否正常生成（可能有 5-7 stages）
- [ ] 检查画布高度是否自适应

**完成标志**: 长文本测试通过

---

#### 7.18 错误处理测试

- [ ] 测试：无 API key → 应报错并提示
- [ ] 测试：文件不存在 → 应报错
- [ ] 测试：LLM 返回无效 JSON → 应重试或报错

**完成标志**: 错误处理正确

---

#### 7.19 文档完善 - README

打开 `README.md`：

- [ ] 添加项目简介
- [ ] 添加安装说明
- [ ] 添加使用示例
- [ ] 添加输出示例截图
- [ ] 添加 License

**完成标志**: README 完整

---

#### 7.20 MVP 完成清单

最终检查：

- [ ] 所有单元测试通过
- [ ] 端到端测试通过
- [ ] 代码无明显 bug
- [ ] 文档完整
- [ ] 可交付物：`roadmap_mvp.svg` 质量达标

**完成标志**: 🎉 MVP 完成！

---

## 📊 进度统计

- **总任务数**: 167
- **已完成**: 0
- **完成率**: 0%

---

## 📝 每日更新日志

### Day 1 (2026-02-21)
- ⬜ 未开始

### Day 2
- ⬜ 未开始

### Day 3
- ⬜ 未开始

### Day 4
- ⬜ 未开始

### Day 5
- ⬜ 未开始

### Day 6
- ⬜ 未开始

### Day 7
- ⬜ 未开始

---

**更新说明**:
- ⬜ 未开始
- 🟨 进行中
- ✅ 已完成
- ❌ 遇到问题（需要记录问题和解决方案）

---

**计划创建**: 2026-02-21
**最后更新**: 2026-02-21
**下次复盘**: Day 7 完成后
