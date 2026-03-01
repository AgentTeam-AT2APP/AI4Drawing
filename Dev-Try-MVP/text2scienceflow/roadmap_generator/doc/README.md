# RoadmapGenerator 文档中心

> 更新（2026-02-26）：代码生成SVG的 Pipeline 2 已从代码库移除。本文档仅面向 Pipeline 1，技术细节中与 Pipeline 2 相关的内容将标注为 Legacy 参考。

欢迎使用 RoadmapGenerator！这里是完整的文档索引。

## 📚 文档导航

### 1. 快速入门

**位置**: `../README.md`
**目标读者**: 所有用户
**内容概要**:
- 功能特性介绍
- 安装配置指南
- CLI命令使用示例
- Python API快速上手
- 输出示例展示

**适合场景**:
- 第一次使用RoadmapGenerator
- 想快速了解功能
- 查找CLI命令语法

---

### 2. 技术文档 (TECHNICAL_GUIDE.md)

**文件**: `TECHNICAL_GUIDE.md` (30 KB, 1,233行)
**目标读者**: 开发者、高级用户
**内容概要**:

#### 系统架构
- 整体架构图
- 模块化设计理念
- 单Pipeline架构（AI图像生成）

#### Pipeline架构
- Pipeline 1: AI图像生成（JSON约束文生图）
- Pipeline 2: 代码生成SVG（Legacy，已移除）
- 性能对比与选择建议（Legacy参考）

#### 核心组件API
- `StructuredExtractor` - 结构化提取器
- `PromptBuilder` - Prompt构建器
- `NanobananaGenerator` - 图像生成器
- `ConstrainedImageGenerator` - 完整AI Pipeline

#### 数据模型
- Pydantic Schema完整定义
- JSON示例和字段说明

#### 配置选项
- 环境变量配置
- 图像生成参数（尺寸、质量、风格）

#### 扩展开发
- 添加新视觉风格
- 提取/Prompt优化

#### 性能优化
- 提取优化（缓存、批量）
- 生成优化（并行）
- 内存优化（流式处理）

#### 故障排查
- 常见问题解决方案
- 调试技巧
- 单元测试方法

**适合场景**:
- 深入了解系统架构
- 查找API使用方法
- 扩展功能开发
- 性能优化需求
- 故障排查

---

### 3. 流程原理 (PROCESS_PRINCIPLES.md)

**文件**: `PROCESS_PRINCIPLES.md` (56 KB, 1,908行)
**目标读者**: 算法研究者、架构师、深度学习开发者
**内容概要**:

#### 整体数据流
- 端到端数据流图（从文本到图像）
- 数据结构演化过程
- 每个阶段的转换逻辑

#### Phase 1: 结构化提取原理
- **LLM提取的挑战**
  - 格式不一致、信息缺失、歧义性、结构复杂
- **Prompt工程策略**
  - System Prompt设计原则
  - Few-shot Examples策略（3个示例类型）
  - Temperature=0的原因
- **JSON Mode工作原理**
  - 内部机制详解
  - 失败率对比（15% → <1%）
- **Schema Validation深度解析**
  - Pydantic验证流程
  - 验证失败处理
  - Auto-fix策略
- **Post-processing语义验证**
  - ID唯一性、引用有效性、位置连续性

#### Phase 2: Prompt构建原理
- **JSON到Prompt转换策略**
- **Prompt分层架构**（4层结构）
  - Layer 1: Style Definition (500B)
  - Layer 2: Layout Constraints (800B)
  - Layer 3: Structure Constraints (3KB) ← 最关键
  - Layer 4: Visual Requirements (700B)
- **约束强度设计**
  - CRITICAL约束（大写、重复3次）
  - IMPORTANT约束（强调）
  - SUGGESTED约束（建议）
- **布局类型自动检测算法**
  - 决策树实现
  - 4种布局类型识别
- **结构约束生成算法**
  - 逐阶段详细约束
  - 数量的精确表达
- **视觉要求参数化**
  - 颜色编码算法
  - 箭头规格生成

#### Phase 3: 图像生成原理
- **UNIAPI调用机制**
  - API Architecture详解
  - 请求/响应格式
- **Diffusion Model原理**
  - 正向过程（加噪）
  - 反向过程（去噪生成）
  - Prompt引导机制
- **约束遵循度分析**
  - 为什么AI不遵循约束？
  - 提高遵循度的3种策略
- **图像尺寸选择原理**
  - 3种尺寸对比（1024×1024, 1792×1024, 1024×1792）
  - 智能尺寸推荐算法
- **Quality参数影响**
  - standard vs hd详细对比
  - DPI影响分析

#### 代码生成Pipeline原理（Legacy，已移除）
- **模板布局计算算法**
  - Canvas尺寸计算公式
  - Stage高度计算（三栏取最大值）
  - 项目定位算法（坐标系统）
- **SVG渲染细节**
  - 文本自动换行算法（中英文混排）
  - 箭头生成算法（贝塞尔曲线）
  - 箭头标记定义
- **多格式导出原理**
  - SVG→PNG转换流程
  - DPI的影响（72/150/300/600）
  - cairosvg工作原理

#### 算法设计决策
- JSON vs XML vs YAML vs Protobuf
- Pydantic vs dataclass
- Prompt vs 结构化对象
- AI生成SVG vs 模板生成
- 每个决策的详细分析

#### 质量保证机制
- **提取质量保证**
  - Schema验证
  - 语义验证
  - 置信度评估算法
- **生成质量保证**
  - Prompt质量检查
  - 生成后验证（图像完整性）

#### 边界情况处理
- **极端输入处理**
  - 超长文本（>5000字符）
  - 超复杂结构（>200复杂度）
- **异常情况恢复**
  - LLM返回错误（重试+自动修复）
  - 图像生成失败（降级策略）

#### 性能数据
- Pipeline性能对比表（时间、成本、质量）
- 质量统计（基于50个真实案例）
  - 提取准确率: 96%
  - AI生成准确率: 82%
  - 代码生成准确率: 100%

**适合场景**:
- 研究算法实现细节
- 理解设计决策背后的原因
- 优化算法性能
- 学术研究和论文写作
- 面试准备和技术分享

---

## 🎯 文档使用建议

### 场景1: 快速上手
```
README.md → 看"使用方法"部分 → 运行第一个示例
```

### 场景2: API集成开发
```
TECHNICAL_GUIDE.md → "核心组件API" → 查看具体类的使用
```

### 场景3: 扩展功能
```
TECHNICAL_GUIDE.md → "扩展开发" → 按步骤添加新组件
```

### 场景4: 性能优化
```
TECHNICAL_GUIDE.md → "性能优化"
PROCESS_PRINCIPLES.md → "性能数据"
```

### 场景5: 故障排查
```
TECHNICAL_GUIDE.md → "故障排查" → 查找具体问题
PROCESS_PRINCIPLES.md → "边界情况处理"
```

### 场景6: 深度学习原理
```
PROCESS_PRINCIPLES.md → "Phase 3: 图像生成原理" → "Diffusion Model"
```

### 场景7: Prompt工程研究
```
PROCESS_PRINCIPLES.md → "Phase 2: Prompt构建原理" → "约束强度设计"
```

---

## 📊 文档统计

| 文档 | 大小 | 行数 | 目标读者 | 阅读时间 |
|------|------|------|---------|---------|
| README.md | 8KB | 158行 | 所有用户 | 10分钟 |
| TECHNICAL_GUIDE.md | 32KB | 1,237行 | 开发者 | 30分钟 |
| PROCESS_PRINCIPLES.md | 60KB | 1,912行 | 研究者 | 60分钟 |
| **总计** | **100KB** | **3,307行** | - | **100分钟** |

---

## 🔗 相关资源

### 代码仓库
- **主项目**: `/Users/oujiazhan/Desktop/实验室/社团/代码/AI4Drawing`
- **RoadmapGenerator**: `Dev-Try-MVP/text2scienceflow/roadmap_generator/`

### 测试数据
- **示例文本**: `examples/ai_education_research_method.txt`
- **示例JSON**: `examples/example_0.json`

### 测试套件
- **单元测试**: `tests/` (3个测试文件)
- **运行测试**: `pytest tests/ -v`

---

## 📝 文档更新日志

### v1.1.0 (2026-02-26)
- ✅ 标记 Pipeline 2 为 Legacy（已移除）
- ✅ 更新示例JSON路径与测试统计

### v1.0.0 (2026-02-25)
- ✅ 创建 TECHNICAL_GUIDE.md (技术文档)
- ✅ 创建 PROCESS_PRINCIPLES.md (流程原理)
- ✅ 创建 README.md (文档索引)

---

## 🤝 贡献

如发现文档问题或有改进建议，请：
1. 查看已有文档是否覆盖
2. 确认是否为文档问题（而非代码bug）
3. 提交Issue或Pull Request

---

## 📧 联系方式

**开发团队**: AI4Drawing
**技术支持**: Claude Sonnet 4.5
**最后更新**: 2026-02-25
