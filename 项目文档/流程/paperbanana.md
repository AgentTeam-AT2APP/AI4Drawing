# PaperBanana 流程原理详解

> 版本：1.0.0  
> 更新日期：2026-03-07  
> 说明：本文基于当前仓库 `main` 分支代码实现（多智能体参考驱动生成框架）

## 目录

- [整体架构](#整体架构)
- [流程总览（多智能体编排）](#流程总览多智能体编排)
- [Step 0: 启动与配置加载原理](#step-0-启动与配置加载原理)
- [Step 1: 输入标准化与任务分发原理](#step-1-输入标准化与任务分发原理)
- [Step 2: Retriever 检索原理](#step-2-retriever-检索原理)
- [Step 3: Planner 规划原理](#step-3-planner-规划原理)
- [Step 4: Stylist 风格增强原理](#step-4-stylist-风格增强原理)
- [Step 5: Visualizer 渲染原理（双路径）](#step-5-visualizer-渲染原理双路径)
- [Step 6: Critic 闭环迭代原理](#step-6-critic-闭环迭代原理)
- [Step 7: 评测与结果落盘原理](#step-7-评测与结果落盘原理)
- [实验模式设计（exp_mode）](#实验模式设计exp_mode)
- [算法设计决策](#算法设计决策)
- [质量保证机制](#质量保证机制)
- [附录：关键数据结构与输出字段](#附录关键数据结构与输出字段)

---

## 整体架构

### 系统概览

```
PaperBanana
├─ 参考驱动（Retriever 先找相似样例）
├─ 多智能体串联（Planner / Stylist / Visualizer / Critic）
├─ 闭环优化（Critic ↔ Visualizer 多轮）
└─ 双任务支持（diagram 图解 / plot 统计图）
```

### 核心设计理念

1. **参考先行**：先检索 Top-K 参考图再生成，降低“无先验”幻觉。
2. **职责拆分**：语义规划、风格修饰、渲染、批评分层执行，便于替换。
3. **可回退闭环**：Critic 轮次失败时回退到上一轮可用图，保证可用性。
4. **双通道渲染**：`diagram` 直接图像生成；`plot` 代码生成后执行。
5. **统一编排器**：`PaperVizProcessor` 统一调度不同实验模式。

---

## 流程总览（多智能体编排）

### 端到端数据流

```
┌──────────────────────────────────────────────────────────────────────┐
│ INPUT                                                              │
│                                                                    │
│ A) CLI: data/PaperBananaBench/{diagram|plot}/{split}.json         │
│ B) Demo: 用户文本 + caption（可复制为多候选并发生成）                │
└──────────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌──────────────────────────────────────────────────────────────────────┐
│ Step 0: 配置加载（ExpConfig + model_config.yaml + API Clients）     │
│ - 解析 exp_mode / retrieval_setting / task_name / max_critic_rounds │
│ - 初始化 Gemini / OpenAI / Anthropic 客户端                         │
└──────────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌──────────────────────────────────────────────────────────────────────┐
│ Step 1: 输入标准化与任务分发                                         │
│ - 统一字段：content / visual_intent / additional_info / ...         │
│ - 按 exp_mode 选择后续 Agent 链路                                   │
└──────────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌──────────────────────────────────────────────────────────────────────┐
│ Step 2: RetrieverAgent（可选）                                      │
│ - retrieval_setting: auto | manual | random | none                 │
│ - 输出 top10_references + retrieved_examples                        │
└──────────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌──────────────────────────────────────────────────────────────────────┐
│ Step 3: PlannerAgent                                                │
│ - few-shot（文本+参考图）构建 Prompt                                │
│ - 输出 target_{task}_desc0                                          │
└──────────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌──────────────────────────────────────────────────────────────────────┐
│ Step 4: StylistAgent（可选）                                        │
│ - 融合 neurips2025_{task}_style_guide.md                            │
│ - 输出 target_{task}_stylist_desc0                                  │
└──────────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌──────────────────────────────────────────────────────────────────────┐
│ Step 5: VisualizerAgent                                             │
│ - diagram: 直接调用图像生成模型                                     │
│ - plot: 先生成 matplotlib 代码，再子进程执行绘图                     │
│ - 输出 *_base64_jpg                                                  │
└──────────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌──────────────────────────────────────────────────────────────────────┐
│ Step 6: CriticAgent（可选，多轮）                                   │
│ - 生成 critic_suggestions + revised_description                     │
│ - 与 Visualizer 形成迭代闭环，直到“无需修改”或失败                   │
└──────────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌──────────────────────────────────────────────────────────────────────┐
│ Step 7: Eval + Save                                                 │
│ - 与 GT 图进行 referenced 对比评测（4维+overall）                    │
│ - 增量保存结果 JSON（main.py 每10条落盘）                            │
└──────────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌──────────────────────────────────────────────────────────────────────┐
│ OUTPUT                                                              │
│ - results/{dataset}_{task}/{timestamp}_{ret}ret_{mode}_{split}.json│
│ - 包含中间字段、最终图像（base64）、评测结果                         │
└──────────────────────────────────────────────────────────────────────┘
```

---

## Step 0: 启动与配置加载原理

### 核心职责

1. 构造 `ExpConfig`（实验上下文）。
2. 解析模型名称与 API Key（优先环境变量，其次 `configs/model_config.yaml`）。
3. 初始化客户端（Gemini/OpenAI/Anthropic）。

### 关键设计点

- `ExpConfig.__post_init__` 会自动创建结果目录：
  - `results/PaperBananaBench_diagram/`
  - `results/PaperBananaBench_plot/`
- 若未显式传入模型名，会从 `defaults.model_name` / `defaults.image_model_name` 兜底读取。
- `generation_utils` 采用统一重试封装，含指数退避，避免瞬时 API 抖动导致全链路失败。

---

## Step 1: 输入标准化与任务分发原理

### CLI 路径（`main.py`）

- 从 `data/PaperBananaBench/{task}/{split}.json` 读取样本列表。
- 并发处理（`max_concurrent=10`），每 10 条增量保存一次。

### Demo 路径（`demo.py`）

- 接受 `method_content + caption`。
- 复制为多个候选（默认 10 个）并并行生成。
- 注入 `candidate_id`、`max_critic_rounds`、`additional_info.rounded_ratio`。

### 统一输入字段（核心）

```
{
  "content": "...或结构化数据...",
  "visual_intent": "...caption/intent...",
  "additional_info": {"rounded_ratio": "16:9"},
  "max_critic_rounds": 3
}
```

---

## Step 2: Retriever 检索原理

### 目标

从 `ref.json` 候选池中选出最相关参考样例（通常 Top10）用于 Planner few-shot。

### 四种检索策略

1. `none`：不检索，`top10_references=[]`。
2. `manual`：读取人工样例（diagram 模式下 `agent_selected_12.json` 截前10）。
3. `random`：从 `ref.json` 随机采样 10 个 id。
4. `auto`：LLM 对目标输入和候选池进行语义匹配，输出 JSON id 列表。

### 稳健性处理

- 若 `ref.json` 缺失，`auto/random` 自动降级为 `none`。
- 解析使用 `json_repair`，降低模型返回非严格 JSON 的失败率。

---

## Step 3: Planner 规划原理

### 目标

把 `content + visual_intent` 转换成“可渲染的高细节文字描述”。

### 关键流程

1. 从 `top10_references` 取回完整参考样本。
2. 组织 few-shot 上下文：每个示例包含文本上下文 + 参考图像。
3. 追加目标任务描述，要求输出详细设计说明。
4. 写回：
   - `target_diagram_desc0` 或 `target_plot_desc0`

### 设计价值

- 先“语义规划”再“视觉渲染”，显著降低直接出图时的结构遗漏。

---

## Step 4: Stylist 风格增强原理

### 目标

在不破坏语义结构的前提下，把 Planner 文本升级为“会议级审美规范”描述。

### 风格来源

- `style_guides/neurips2025_diagram_style_guide.md`
- `style_guides/neurips2025_plot_style_guide.md`

### 输入输出

- 输入：`target_{task}_desc0 + style guide + 原始上下文`
- 输出：`target_{task}_stylist_desc0`

### 约束原则

1. 优先保留原语义结构，不做内容重写。
2. 只在必要处补充配色、字体、边框、留白等视觉参数。
3. 对已有高质量风格可“保留而非强行同质化”。

---

## Step 5: Visualizer 渲染原理（双路径）

### 路径A：diagram（直接图像生成）

1. 使用 `image_model_name` 调用图像模型（Gemini image 或 OpenAI GPT-Image）。
2. `response_modalities=["IMAGE"]` 返回 PNG base64。
3. 后处理统一转 JPEG base64（`convert_png_b64_to_jpg_b64`）。

输出字段示例：
- `target_diagram_desc0_base64_jpg`
- `target_diagram_stylist_desc0_base64_jpg`
- `target_diagram_critic_desc{i}_base64_jpg`

### 路径B：plot（代码生成 + 执行）

1. 先让模型输出 matplotlib 代码文本。
2. 子进程执行代码（`ProcessPoolExecutor`）生成 JPEG。
3. 记录代码与图像：
   - `target_plot_desc0_code`
   - `target_plot_desc0_base64_jpg`

### 关键设计点

- plot 路径把“表达”与“渲染”分离，便于失败定位（代码错误 vs 视觉质量）。
- diagram 路径直接视觉生成，更适合复杂示意图。

---

## Step 6: Critic 闭环迭代原理

### 目标

对当前图像进行多轮审查，给出改进建议并迭代更新描述。

### 迭代机制

1. 第 0 轮输入来自：
   - `planner`（`dev_planner_critic`）
   - 或 `stylist`（`dev_full`）
2. Critic 输出：
   - `target_{task}_critic_suggestions{i}`
   - `target_{task}_critic_desc{i}`
3. 若建议为 `No changes needed.`，提前停止。
4. 每轮调用 Visualizer 重新出图。
5. 若新图失败，回退到上一轮可用图并终止。

### 最终选择

- `eval_image_field` 始终指向“当前最佳可用图”字段，用于后续评测。

---

## Step 7: 评测与结果落盘原理

### referenced 评测维度

1. `faithfulness`
2. `conciseness`
3. `readability`
4. `aesthetics`

### 评测输入

- Human GT 图（`path_to_gt_image`）
- Model 生成图（`eval_image_field` 指向的 base64 图）
- 原始 `content + visual_intent`

### overall 规则

- Tier 1：`faithfulness + readability`
- Tier 2：若 Tier 1 平局，再看 `conciseness + aesthetics`
- 输出 `overall_outcome` 与规则路径说明。

### 持久化

- CLI：每 10 条样本增量保存一次，结束后最终保存。
- Demo：支持单图下载、JSON 下载、批量 ZIP 下载。

---

## 实验模式设计（exp_mode）

```
vanilla
  输入 -> VanillaAgent -> 输出图

dev_planner
  Retriever -> Planner -> Visualizer

dev_planner_stylist
  Retriever -> Planner -> Stylist -> Visualizer

dev_planner_critic / demo_planner_critic
  Retriever -> Planner -> Visualizer -> (Critic <-> Visualizer)*

dev_full / demo_full
  Retriever -> Planner -> Stylist -> Visualizer -> (Critic <-> Visualizer)*

dev_polish
  PolishAgent（基于GT图做风格润色）

dev_retriever
  仅检索，不出图
```

---

## 算法设计决策

### 为什么先检索再规划？

- 纯零样本提示难以稳定复现“学术图语法”。
- 参考样例提供结构先验和风格先验，减少描述漂移。

### 为什么把 Stylist 独立成 Agent？

- 把“语义正确性”和“视觉美学”解耦，降低单 Agent 目标冲突。
- 能复用同一 Planner 输出适配不同风格指南。

### 为什么 Critic 要闭环？

- 单次生成难以同时保证可读性、忠实性和审美。
- 迭代改写描述比直接重画可控性更高。

### 为什么 plot 走代码执行？

- 统计图核心是数值准确性，代码路径可验证、可复现、可审计。

---

## 质量保证机制

### 关键质量闸门

1. **检索阶段**
   - 数据缺失自动降级（防止流程中断）。
2. **生成阶段**
   - API 重试 + 指数退避。
   - 图像后处理失败时跳过无效结果。
3. **迭代阶段**
   - Critic 触发“无需修改”即早停。
   - 新图失败自动回退上一轮最佳图。
4. **评测阶段**
   - 若模型图缺失，按规则记为 Human 胜，避免评测崩溃。

### 工程稳健性补充

- 并发由 `Semaphore` 控制，避免突发请求压垮 API。
- 所有关键中间结果回写到样本字典，便于可视化与排障。

---

## 附录：关键数据结构与输出字段

### 常见中间字段

```
top10_references
retrieved_examples
target_diagram_desc0
target_diagram_stylist_desc0
target_diagram_critic_suggestions0
target_diagram_critic_desc0
target_diagram_critic_desc0_base64_jpg
eval_image_field
faithfulness_outcome
overall_outcome
```

### 结果文件结构（示意）

```json
{
  "filename": "...",
  "content": "...",
  "visual_intent": "...",
  "top10_references": ["ref_12", "ref_8", "..."],
  "target_diagram_desc0": "...",
  "target_diagram_desc0_base64_jpg": "...",
  "target_diagram_critic_suggestions0": "...",
  "target_diagram_critic_desc0": "...",
  "target_diagram_critic_desc0_base64_jpg": "...",
  "eval_image_field": "target_diagram_critic_desc0_base64_jpg",
  "faithfulness_outcome": "Model",
  "readability_outcome": "Tie",
  "overall_outcome": "Model"
}
```

---

## 总结

PaperBanana 的核心不是“单次出图”，而是“参考驱动 + 多角色分工 + 迭代纠偏”的系统化生成。  
在工程上，它通过统一编排器把检索、规划、风格、渲染、评测串成可配置流水线；在算法上，它通过 Critic 闭环把图像质量从一次性结果提升为可持续优化过程。