# 🎨 AI生成学术图表的可行性分析

> **核心问题**: 能否用AI自动生成三张示例图？
> **更新时间**: 2026-02-22

---

## 一、三张示例图分析

### 📊 图1: 研究技术路线图（截屏2026-01-24.png）

**特征**:
- ✅ **布局类型**: 横向三阶段流程图
- ✅ **结构**: 每个阶段有多个子任务卡片
- ✅ **连接**: 底部红色时间线箭头
- ✅ **复杂度**: ⭐⭐⭐（中等）

**文本描述**:
```
三阶段研究路线：
1. 研究理论构成（研究背景、研究基础、问题剖析等）
2. 研究设计（研究设想、研究思路、研究过程等）
3. 实施及效果评估（绩效评估、推广应用等）
```

---

### 🏗️ 图2: 系统架构图（image copy.png）

**特征**:
- ✅ **布局类型**: 中心辐射架构图
- ✅ **中心节点**: ZeroMQ（大圆形）
- ✅ **周围模块**: 8个功能模块框
- ✅ **连接**: 带标签的箭头连接
- ✅ **复杂度**: ⭐⭐⭐⭐（较高）

**文本描述**:
```
ZeroMQ中心架构：
- 中心: ZeroMQ消息队列
- 左上: CSF核心仿真环境模块（驱动硬盘、Basilisk、cFS等）
- 右上: RUNs高可靠性协议模块（Z3、软硬件协同验证等）
- 左下: HRTs硬件模拟与故障仿真模块（Verilator、Verilog HDL等）
- 右下: ISAs智能安全分析模块（白盒测试、符号执行、数据流水线等）
```

---

### 🔬 图3: 工程化调研流程图（image.png）

**特征**:
- ✅ **布局类型**: 横向三阶段流程图
- ✅ **标题**: Deep Research（美多智能体）驱动的工程化调研：可复用|可追溯|工程导向
- ✅ **结构**: 每个阶段内有详细流程框
- ✅ **连接**: 阶段间箭头 + 底部汇总框
- ✅ **复杂度**: ⭐⭐⭐⭐⭐（高）

**文本描述**:
```
三阶段工程化调研：
1. 阶段一：问题解析与领域识别（总体问题、任务目标、关键领域识别等）
2. 阶段二：子领域文献分析（专家提问、五点法单篇分析、架构梳理等）
3. 阶段三：约束汇总与方法迁移（领域质量统筹、背景问题对齐、方法迁移与融合规则取等）
```

---

## 二、AI生成方案对比

### 方案A: 纯文生图（如AutoFigure）✅ 可行但质量不稳定

**流程**:
```
文本描述
  ↓
文生图模型 (FLUX / Gemini / DALL-E)
  ↓
生成图像 PNG
  ↓ (可选)
SAM3分割 + 多模态LLM转SVG
  ↓
可编辑SVG
```

**优点**:
- ✅ 快速生成（1-3分钟）
- ✅ 视觉效果好（AI理解能力强）
- ✅ 无需手工画图

**缺点**:
- ❌ **质量不可控**（每次生成不同）
- ❌ **细节容易出错**（文字模糊、框位置不准）
- ❌ **难以精确编辑**（需要反复生成）
- ❌ **成本较高**（多次生成 + 多模态LLM）

**适用图表**:
- ✅ **图1**: 结构简单，文生图效果较好
- ⚠️ **图2**: 中心架构复杂，连线容易错乱
- ⚠️ **图3**: 细节过多，文生图难以精确

**现有实现**: AutoFigure-Edit (已有代码)

---

### 方案B: 结构化抽取 + 代码生成（如RoadmapGenerator）✅ 推荐

**流程**:
```
文本描述
  ↓
LLM结构化抽取 (JSON Schema)
  ↓
模板驱动布局计算
  ↓
代码生成SVG (精确坐标)
  ↓
多格式导出 (SVG/PNG/PDF)
```

**优点**:
- ✅ **质量稳定**（每次相同）
- ✅ **精确可控**（坐标、尺寸、颜色）
- ✅ **易于编辑**（SVG可修改）
- ✅ **成本低**（只需一次LLM调用）

**缺点**:
- ❌ **需要预定义模板**（不同布局需要写代码）
- ❌ **视觉美化有限**（基础样式）
- ❌ **开发成本高**（每种布局需要1-2周开发）

**适用图表**:
- ✅ **图1**: 横向三阶段 → 需要`HorizontalLayeredTemplate`（未实现）
- ✅ **图3**: 三阶段流程 → 类似图1，同一模板可支持
- ⚠️ **图2**: 中心架构 → 需要`CenterRadialTemplate`（未实现）

**现有实现**: RoadmapGenerator (已有三栏垂直模板)

---

### 方案C: 混合方案（文生图 + 结构化引导）✅✅ 最优方案

**流程**:
```
文本描述
  ↓
LLM结构化抽取 (JSON Schema)
  ↓ 约束生图
文生图 (Prompt包含节点数量、布局类型)
  ↓
SAM3分割 + 序号标注
  ↓
多模态LLM看图生成SVG (保持结构)
  ↓
SVG验证 + 迭代优化
  ↓
可编辑SVG + 多格式导出
```

**优点**:
- ✅ **质量稳定** (结构化约束)
- ✅ **视觉效果好** (AI美化能力)
- ✅ **灵活性高** (可处理任意布局)
- ✅ **可控可编辑** (SVG输出)

**缺点**:
- ❌ **成本较高** (文生图 + 多模态LLM)
- ❌ **流程复杂** (5-7步处理)

**适用图表**:
- ✅ **图1**: 完美支持
- ✅ **图2**: 完美支持
- ✅ **图3**: 完美支持

**现有实现**: 需要整合AutoFigure + RoadmapGenerator

---

## 三、针对三张图的推荐方案

### 🎯 图1 & 图3: 横向流程图

**最佳方案**: **方案B（结构化抽取 + 代码生成）**

**理由**:
1. 布局规则明确（横向三阶段）
2. 可以用同一个模板`HorizontalLayeredTemplate`
3. 质量稳定，成本低

**实施计划**:
```python
# Step 1: 创建横向模板
class HorizontalLayeredTemplate:
    """横向分层模板"""

    def calculate_layout(self, roadmap: Roadmap) -> LayoutData:
        """
        布局规则:
        - 每个阶段占一个垂直区域
        - 阶段内模块横向排列
        - 底部时间线箭头
        """
        pass

# Step 2: 运行RoadmapGenerator
generator = RoadmapGenerator(
    api_key="...",
    template="horizontal_layered"  # 新增模板
)

outputs = generator.generate(
    method_text="""
    研究分为三个阶段：
    1. 研究理论构成：研究背景、问题剖析、研究基础
    2. 研究设计：研究设想、研究思路、研究过程
    3. 实施及效果评估：绩效评估、推广应用
    """,
    output_dir="outputs/",
    formats=["svg", "png", "pdf"]
)
```

**预期效果**: ⭐⭐⭐⭐⭐（与原图90%相似）

**开发时间**: 5-7天（实现新模板）

---

### 🏗️ 图2: 中心架构图

**最佳方案**: **方案C（混合方案）** 或 **方案A（纯文生图）**

**理由**:
1. 布局不规则（中心辐射，模块大小不一）
2. 连线复杂（带标签，多方向）
3. 代码生成模板开发成本高

**实施方案1: 纯文生图（快速但质量不稳定）**
```python
# 使用AutoFigure-Edit现有代码
from autofigure2 import AutoFigure

af = AutoFigure(api_key="...", model="flux-pro")

result = af.generate(
    method_text="""
    ZeroMQ中心架构：
    - 中心节点：ZeroMQ（大圆形）
    - 左上模块：CSF核心仿真环境（Basilisk、cFS）
    - 右上模块：RUNs高可靠性协议（Z3验证）
    - 左下模块：HRTs硬件模拟（Verilator、Verilog）
    - 右下模块：ISAs智能安全分析（符号执行、数据流）
    - 连接：各模块与中心ZeroMQ相连
    """,
    output_path="outputs/zeromq_arch.svg"
)
```

**预期效果**: ⭐⭐⭐（60-80%相似，需多次生成）

**时间**: 30分钟-2小时（多次调整Prompt）

---

**实施方案2: 代码生成中心架构模板（质量高但开发慢）**
```python
# Step 1: 创建中心辐射模板
class CenterRadialTemplate:
    """中心辐射架构图模板"""

    def calculate_layout(self, roadmap: Roadmap) -> LayoutData:
        """
        布局规则:
        - 中心节点（大圆形）
        - 周围模块按角度分布
        - 自动计算连线路径
        """
        # 1. 中心节点坐标
        center_x = canvas_width / 2
        center_y = canvas_height / 2
        center_radius = 100

        # 2. 周围模块按角度分布
        module_count = len(roadmap.modules)
        angle_step = 360 / module_count

        for i, module in enumerate(roadmap.modules):
            angle = i * angle_step
            distance = 300  # 距离中心的距离

            module_x = center_x + distance * cos(angle)
            module_y = center_y + distance * sin(angle)

            # 计算连线路径
            connection_path = compute_radial_connection(
                from_point=(center_x, center_y),
                to_point=(module_x, module_y),
                label=module.connection_label
            )
```

**预期效果**: ⭐⭐⭐⭐⭐（95%相似）

**开发时间**: 1-2周（实现新模板 + 连线算法）

---

**推荐选择**:
- **快速原型**: 方案1（AutoFigure文生图）
- **生产质量**: 方案2（代码生成模板）

---

## 四、三种方案的成本对比

| 方案 | 开发时间 | 单次生成成本 | 质量稳定性 | 可编辑性 | 支持布局类型 |
|------|----------|--------------|------------|----------|--------------|
| **A: 纯文生图** | 0天（已有） | $0.5-2 | ⭐⭐⭐ | ⭐⭐ | ✅ 任意 |
| **B: 结构化代码** | 5-7天/模板 | $0.05 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⚠️ 需预定义 |
| **C: 混合方案** | 2-3天整合 | $1-3 | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ✅ 任意 |

---

## 五、具体实施建议

### 🚀 快速方案（本周可完成）

**目标**: 生成图1、图2、图3的初版

**方案**: 使用AutoFigure文生图

**步骤**:
```bash
# 1. 使用现有AutoFigure代码
cd AutoFigure-Edit

# 2. 生成图1（研究路线图）
python autofigure2.py \
  --text "三阶段研究路线：研究理论构成、研究设计、实施及效果评估" \
  --output outputs/research_roadmap.svg

# 3. 生成图2（ZeroMQ架构）
python autofigure2.py \
  --text "ZeroMQ中心架构：中心ZeroMQ节点，周围4个功能模块..." \
  --output outputs/zeromq_arch.svg

# 4. 生成图3（工程化调研）
python autofigure2.py \
  --text "Deep Research工程化调研三阶段：问题解析、文献分析、方法迁移" \
  --output outputs/deep_research.svg
```

**预期时间**: 2-4小时（包括多次调整Prompt）

**预期质量**: ⭐⭐⭐ (60-80%相似)

---

### 🎯 高质量方案（2-3周完成）

**目标**: 生成稳定、可编辑、高质量的图表

**方案**: 扩展RoadmapGenerator

**步骤**:

**Week 1: 实现横向模板**
```python
# 1. 创建templates/horizontal_layered.py
class HorizontalLayeredTemplate(BaseTemplate):
    """横向分层模板（图1、图3适用）"""

    def calculate_layout(self, roadmap: Roadmap) -> LayoutData:
        # 横向三阶段布局
        # 底部时间线箭头
        # 阶段内模块自适应排列
        pass

# 2. 测试生成图1
generator = RoadmapGenerator(template="horizontal_layered")
generator.generate(method_text=..., output_dir="outputs/")
```

**Week 2: 实现中心架构模板**
```python
# 1. 创建templates/center_radial.py
class CenterRadialTemplate(BaseTemplate):
    """中心辐射架构图模板（图2适用）"""

    def calculate_layout(self, roadmap: Roadmap) -> LayoutData:
        # 中心节点坐标
        # 周围模块角度分布
        # 自动连线算法
        pass

# 2. 测试生成图2
generator = RoadmapGenerator(template="center_radial")
generator.generate(method_text=..., output_dir="outputs/")
```

**Week 3: 优化与测试**
- Prompt优化（label长度限制）
- 配色方案扩展
- 多次测试验证

**预期质量**: ⭐⭐⭐⭐⭐ (90-95%相似)

---

### 🌟 最优方案（1个月完成）

**目标**: 支持任意布局 + 高质量 + 可编辑

**方案**: 整合AutoFigure + RoadmapGenerator

**架构**:
```
文本描述
  ↓
RoadmapGenerator结构化抽取 (JSON Schema)
  ↓
判断布局类型：
  ├─ 规则布局（图1、图3）→ 代码生成模板
  └─ 复杂布局（图2）→ AutoFigure文生图 + SVG优化
  ↓
统一SVG输出 + 验证优化
  ↓
多格式导出
```

**开发任务**:
1. Week 1-2: 实现2个新模板（横向、中心架构）
2. Week 3: 整合AutoFigure作为fallback
3. Week 4: 自动布局检测 + 模板选择器

**预期质量**: ⭐⭐⭐⭐⭐ (95%+相似)

---

## 六、总结与推荐

### ✅ 您的三张图可以用AI生成！

| 图表 | 推荐方案 | 预期质量 | 开发时间 |
|------|----------|----------|----------|
| **图1: 研究路线图** | 结构化代码生成 | ⭐⭐⭐⭐⭐ | 5-7天 |
| **图2: ZeroMQ架构** | 文生图（快速）/ 代码生成（高质量） | ⭐⭐⭐ / ⭐⭐⭐⭐⭐ | 2小时 / 1-2周 |
| **图3: 工程化调研** | 结构化代码生成（同图1模板） | ⭐⭐⭐⭐⭐ | 5-7天 |

---

### 🎯 我的建议

#### **如果您需要快速原型** (本周):
→ 使用AutoFigure文生图（2-4小时）
→ 质量60-80%，可快速迭代

#### **如果您需要生产质量** (2-3周):
→ 扩展RoadmapGenerator（2个新模板）
→ 质量90-95%，稳定可控

#### **如果您需要通用解决方案** (1个月):
→ 整合AutoFigure + RoadmapGenerator
→ 质量95%+，支持任意布局

---

### 🚀 下一步行动

**您想要**:

**A. 立即体验文生图** (最快)
- 我帮您用AutoFigure生成三张图
- 预期时间：2-4小时
- 立即可用

**B. 开发高质量模板** (推荐)
- 我帮您实现横向模板 + 中心架构模板
- 预期时间：2-3周
- 生产级质量

**C. 探讨其他方案**
- 如果您有其他想法或需求
- 我们可以深入讨论

---

**文档创建日期**: 2026-02-22
**核心结论**: ✅ 可以用AI生成，推荐"结构化代码生成"方案
**推荐下一步**: 先用AutoFigure快速测试，再开发高质量模板
