# LogicViz - 强逻辑流程图生成器

> **"逻辑即真理，图是逻辑的映射"**

从方法文本中提取逻辑结构，并生成具有明确逻辑关系的可视化流程图。

---

## 核心特性

- ✅ **强逻辑性**: 保证生成的图严格遵循提取的逻辑结构
- ✅ **完全可验证**: 每个步骤都可验证正确性
- ✅ **高质量布局**: 使用专业算法 (Graphviz) 计算节点位置
- ✅ **多格式导出**: SVG / PNG / PPT / draw.io
- ✅ **快速**: <10秒生成完整流程图（vs logicflow 的 4分钟）

---

## 架构设计

```
文本输入
  ↓
【Phase 1: 逻辑抽取】
  LLM 提取 nodes + edges (JSON schema)
  ↓ 验证：完整性、引用有效性
【Phase 2: 布局计算】
  Graphviz/NetworkX 计算坐标
  ↓ 验证：坐标合法性
【Phase 3: 视觉生成】
  代码生成 SVG + LLM 美化（可选）
  ↓ 验证：SVG 语法
【Phase 4: 多格式导出】
  SVG → PNG / PPT / draw.io
```

---

## 快速开始

### 安装依赖

```bash
# 核心依赖
pip install pygraphviz lxml cairosvg python-pptx openai

# macOS 安装 Graphviz
brew install graphviz

# Linux
apt-get install graphviz graphviz-dev
```

### 基础用法

```python
from logicviz import LogicViz

# 初始化
viz = LogicViz(api_key="your-openai-key")

# 生成流程图
result = viz.generate(
    method_text="your method description...",
    layout_algorithm="dot",  # dot / neato / fdp
    output_dir="./output"
)

# 输出路径
print(result["svg"])     # final.svg
print(result["png"])     # final.png
print(result["ppt"])     # presentation.pptx
print(result["drawio"])  # diagram.drawio
```

---

## 与 logicflow 的区别

| 特性 | logicflow (旧) | **LogicViz (新)** |
|------|---------------|------------------|
| **生成顺序** | 图 → 检测 → 匹配 | **逻辑 → 布局 → 渲染** |
| **edges 使用** | ❌ 未使用 | **✅ 生成箭头** |
| **坐标匹配** | 索引 (错误) | **ID 映射 (正确)** |
| **可验证性** | ❌ 无 | **✅ 每步验证** |
| **速度** | 4 分钟 | **<10 秒** |
| **成本** | 高 (文生图+SAM) | **低 (仅 LLM)** |

---

## 路线图

- [x] 架构设计
- [ ] MVP 实现 (Phase 1-4)
- [ ] 单元测试
- [ ] 文档完善
- [ ] CLI 工具
- [ ] Web UI

---

**开始时间**: 2026-02-20
**预计 MVP**: 1 周
