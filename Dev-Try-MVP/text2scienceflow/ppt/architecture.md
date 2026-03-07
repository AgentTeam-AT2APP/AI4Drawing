# PPT（paper2fig_with_sam）架构文档

> 文档目标：说明 `ppt` 模块中 `paper2fig_with_sam` 工作流的端到端架构、数据流、逐步原理、关键设计决策、质量机制与性能特征。  
> 适用实现：`script/run_paper2figure.py` + `dataflow_agent/workflow/wf_paper2figure_with_sam.py`。  
> 更新日期：2026-03-07

---

## 目录

- [1. 系统定位](#1-系统定位)
- [2. 总体架构](#2-总体架构)
- [3. ASCII 数据流图](#3-ascii-数据流图)
- [4. 工作流逐步原理](#4-工作流逐步原理)
- [5. 关键数据结构](#5-关键数据结构)
- [6. 关键设计决策](#6-关键设计决策)
- [7. 质量机制](#7-质量机制)
- [8. 性能说明](#8-性能说明)
- [9. 产物与目录规范](#9-产物与目录规范)
- [10. 已知风险与改进建议](#10-已知风险与改进建议)

---

## 1. 系统定位

### 1.1 核心目标

`paper2fig_with_sam` 的目标是把论文输入（以 PDF 为主）转成可编辑 PPT，核心路径为：

- 论文文本理解 -> 生成图示描述
- 文生图生成“内容图”和“空框布局图”
- 基于 SAM/MinerU 提取布局层和内容层
- 内容层图标抠图、文本还原
- 叠加输出 PPT（并导出 `.drawio`）

### 1.2 当前范围

该工作流当前主入口默认输入是 `PDF`，也支持 `TEXT` 路径。

- `PDF`：先做 idea 提取，再做图示描述
- `TEXT`：跳过 idea 提取，直接图示描述

### 1.3 非目标

- 不保证“视觉语义”和论文事实 100% 一致（LLM 生图与解析存在偏差）
- 不保证所有图标都可稳定矢量化（EMF/SVG 仍受上游结果质量影响）
- 不做页面级多页编排（本流程聚焦单页生成 + 调试页）

---

## 2. 总体架构

系统分为 4 层：

1. 入口与恢复层
- `script/run_paper2figure.py` 构建初始 `Paper2FigureState`
- 支持 `--resume` / `--resume-from` 断点续跑

2. 编排层（LangGraph）
- `workflow/__init__.py` 自动发现 `wf_*.py`
- `RuntimeRegistry` 注册 `paper2fig_with_sam`
- `GenericGraphBuilder` 构建有向状态图并执行

3. Agent 与工具层
- Agent 节点：`paper_idea_extractor`、`figure_desc_generator`
- 工具链：图像生成编辑、SAM 分割、MinerU 解析、RMBG 抠图、EMF 转换、PPT 写入

4. 状态与产物层
- 统一状态容器 `Paper2FigureState`
- 统一输出目录 `outputs/paper2figure/<run_id>/...`
- 节点级 checkpoint 持久化

---

## 3. ASCII 数据流图

### 3.1 主流程图

```text
┌────────────────────────────────────────────────────────────────────┐
│ Input                                                             │
│ PDF/TEXT + API config + model config + optional resume info       │
└────────────────────────────────────────────────────────────────────┘
                                │
                                ▼
               ┌────────────────────────────────────┐
               │ _start_                            │
               │ init result_path + select entry    │
               └────────────────┬───────────────────┘
                                │
                ┌───────────────┴────────────────┐
                │                                │
                ▼                                ▼
      paper_idea_extractor (PDF)         figure_desc_generator (TEXT)
                │                                │
                └───────────────┬────────────────┘
                                ▼
                    figure_generator
                  (fig_draft + fig_layout)
                                │
                                ▼
                    figure_layout_sam
             (layout boxes -> PNG -> SVG -> EMF)
                                │
                                ▼
                    figure_mask_generator
            (MinerU recursive parse -> fig_mask)
                                │
                                ▼
                 figure_icon_bg_remover
                  (RMBG remove background)
                                │
                                ▼
                 figure_ppt_generator
     (Slide1 compose + Slide2 EMF debug + Slide3 full PNG)
                                │
                                ▼
                               END
```

### 3.2 目录与中间产物流

```text
outputs/paper2figure/<run_id>/
├── fig_<ts>.png                      # 内容图
├── layout_<ts>.png                   # 空框布局图
├── layout_items/                     # SAM 布局裁切与矢量化中间产物
│   ├── layout_*.png
│   ├── layout_*.svg
│   └── layout_*.emf
├── mineru_recursive/ or mineru_sub_images/
├── icons_raw/
├── icons/                            # 去背景图标
├── presentation_<ts>.pptx
├── diagram_<ts>.drawio
└── checkpoints/
    ├── <node>.json
    └── latest.json
```

---

## 4. 工作流逐步原理

## Step 0：状态初始化与入口决策

执行点：`_start_` + `set_entry_node`

- 若 `state.result_path` 为空，自动创建 `outputs/paper2figure/<timestamp>`
- 若 `request.resume_from` 有效，优先从指定节点恢复
- 否则按输入类型分流：
  - `PDF` -> `paper_idea_extractor`
  - `TEXT` -> `figure_desc_generator`

同时每个业务节点都被 `_wrap_with_checkpoint` 包裹，节点结束后自动落盘 checkpoint。

## Step 1：论文思想提取（可选）

节点：`paper_idea_extractor_node`

- 通过 pre_tool 提取论文标题与前 10 页文本（截断到约 12000 字符）
- Agent 生成 `paper_idea`
- 结果写入 `state.paper_idea`

适用场景：`PDF` 输入。

## Step 2：图示描述生成

节点：`figure_desc_generator_node`

- 基于 `paper_idea` + `state.request.style` 生成图示 prompt
- 根据 `figure_complex` 切换不同提示模板（easy/mid/hard）
- 使用 ReAct Agent（可重试）

输出：结构化或文本化 `fig_desc`，供下一步生图。

## Step 3：双阶段图像生成（内容图 + 空布局图）

节点：`figure_generator_node`

阶段 A：生成内容图
- 使用 Step 2 prompt（或回退默认 prompt）
- 调用 `generate_or_edit_and_save_image_async`
- 保存 `fig_<ts>.png` 到本次输出目录

阶段 B：基于内容图编辑成空布局图
- 固定 `TEMPLATE_EDIT_PROMPT` 去除内部文本和图标，保留外层框架与箭头
- 保存 `layout_<ts>.png`
- 若编辑失败，自动回退：复制内容图作为布局图

## Step 4：布局层 SAM 分割与矢量化

节点：`figure_layout_sam_node`

- 优先调用远程 SAM 服务（默认 URL `localhost:8020`）
- 失败时回退本地 `segment_layout_boxes`
- 本地模式要求 checkpoint 有效（缺失/过小会报错中断）

后处理：
- 对 SAM 结果按 `min_area/min_score/iou/top_k` 过滤与 NMS
- 每个布局实例裁切为 `layout_*.png`
- 位图转 SVG（vtracer）再转 EMF（Inkscape）
- 保存 `bbox_px`（像素坐标）用于后续 PPT 精确放置

## Step 5：内容层解析（MinerU + 递归）

节点：`figure_mask_generator_node`

输入：`fig_draft_path`（内容图）

- 优先 HTTP MinerU 递归解析，失败回退本地 CLI MinerU
- 若顶层元素过少（<= 阈值），触发“按 SAM 布局子图再解析”策略：
  - 从大图按布局框裁子图
  - 对每个子图单独 MinerU
  - 子图坐标映射回整图坐标系

输出 `state.fig_mask`：
- 文本块：`type=text` + `text` + `bbox`
- 非文本块：裁成图标 `type=image` + `img_path` + `bbox`

异常策略：关键失败时不抛出中断，回退为 `fig_mask=[]` 继续流程。

## Step 6：图标去背景

节点：`figure_icon_bg_remover_node`

- 遍历 `fig_mask` 中的 `image/table`
- 调用 RMBG-2.0 扣出透明图，更新 `img_path`
- 处理完成后显式释放 RMBG 模型显存

异常策略：
- 单元素失败仅告警并继续
- 全局失败跳过本步骤但不中断主流程

## Step 7：PPT 组装与导出

节点：`figure_ppt_generation_node`

创建单个 `.pptx`，含 3 页：

1. 组合页（主交付页）
- 底层：layout EMF（来自 SAM->SVG->EMF）
- 上层：MinerU 提取文本和图像

2. EMF 调试页
- 仅渲染 layout EMF，便于定位布局错位

3. Full PNG 页
- 将 `fig_draft_path` 按像素比例铺满整页

坐标体系：
- 统一使用 `像素 -> 英寸 (96dpi) -> Emu` 转换
- 页面尺寸根据原图像素设定，超过 PPT 限制（56 英寸）时缩放

附加产物：
- 调用 `export_drawio` 导出 `.drawio`

---

## 5. 关键数据结构

### 5.1 `Paper2FigureRequest`

本流程核心字段：
- `input_type`: `PDF` / `TEXT`
- `gen_fig_model`, `fig_desc_model`
- `bg_rm_model`
- `style`, `figure_complex`
- `resume_from`, `resume_run_id`

### 5.2 `Paper2FigureState`

本流程关键状态字段：
- 输入/描述：`paper_file`, `paper_idea`, `fig_desc`
- 图像路径：`fig_draft_path`, `fig_layout_path`
- 解析结果：`layout_items`, `fig_mask`
- 输出路径：`result_path`, `ppt_path`, `drawio_path`
- 运行控制：`run_id`, `last_completed_node`, `mask_detail_level`, `mineru_port`

### 5.3 `layout_items` 与 `fig_mask` 语义分层

- `layout_items`：背景框架层（外框、箭头框架、EMF 目标）
- `fig_mask`：内容层（文本和图标）

该分层是“背景可调 + 内容可替换”的核心。

---

## 6. 关键设计决策

### 决策 1：双图策略（内容图 + 空布局图）

原因：
- 直接在一张图上做布局与内容提取容易互相干扰
- 空布局图更适合 SAM 抽取“结构框架”

代价：
- 多一次图像编辑调用
- 需要维护两条图像路径和对齐关系

### 决策 2：布局层与内容层分离

原因：
- 布局层以 EMF 为主便于在 PPT 中保持结构
- 内容层（文本/图标）可独立替换和迭代

代价：
- 需要严格坐标换算保证叠加对齐

### 决策 3：多级回退（SAM 与 MinerU）

原因：
- 远程服务易受网络与进程状态影响
- 本地回退保证可运行性

代价：
- 本地模型依赖更重，首轮加载更慢

### 决策 4：节点级 checkpoint

原因：
- 多模型多步骤流程耗时长，失败代价高
- 支持 `--resume` 从中间节点继续

代价：
- 需要维护状态序列化与版本兼容

### 决策 5：统一像素坐标体系

原因：
- SAM/MinerU/图像裁切均天然在像素域
- PPT 写入前一次性转换英寸最稳定

代价：
- 需要处理归一化 bbox 与像素 bbox 混用场景

---

## 7. 质量机制

### 7.1 运行可靠性

- 每节点 checkpoint：`save_p2f_checkpoint`
- 脚本支持 `--resume` 与 `--resume-from`
- 自动推断下一个节点（通过 `_NODE_ORDER` + `last_completed_node`）

### 7.2 输入与配置稳健性

- `--resume-from` 必须与 `--resume` 搭配
- 远程失败回退本地（SAM/MinerU）
- 本地 SAM checkpoint 严格校验，避免“伪跳过”

### 7.3 分割与后处理质量

SAM 后处理链：
- 面积/置信度过滤
- NMS（bbox/mask）
- Top-K 控制

显著降低碎片 mask 和重复框。

### 7.4 解析质量与兜底

- MinerU 元素过少时，触发“布局子图再解析”策略
- 子图解析失败时继续其他子图
- 全局异常时回退空 `fig_mask`，保证流程可输出 PPT

### 7.5 资源回收

- `free_sam_model` 释放 SAM 模型与 CUDA cache
- `free_bg_rm_model` 释放 RMBG 模型与 CUDA cache
- 模型单例缓存减少重复加载开销

### 7.6 输出可调试性

- 主 PPT 外额外输出 EMF 调试页
- 导出 `.drawio` 作为结构互操作格式
- 丰富日志（节点名、bbox、尺寸、路径）便于复盘

---

## 8. 性能说明

### 8.1 主要耗时段

1. 图像生成/编辑（外部 API）
2. SAM 分割 + 裁切 + SVG/EMF 转换
3. MinerU 递归解析（尤其高 `mask_detail_level`）
4. RMBG 去背景（多图标时线性增长）

### 8.2 复杂度特征

- SAM 后处理近似 `O(N^2)`（NMS 对实例两两比较）
- MinerU 递归复杂度与分支深度相关，近似指数扩张风险
- 图标抠图与 PPT 插入基本随元素数量线性增长

### 8.3 现有性能优化

- 模型缓存：SAM/RMBG 单例缓存
- Top-K 截断控制布局实例上限
- 文本提取前 10 页并截断字符，限制首轮上下文体积
- 失败快速回退，避免长时间阻塞

### 8.4 内存与显存

- 关键节点结束后显式回收显存
- 高分辨率图会导致更高显存和 I/O 压力
- PPT 页面尺寸超过上限时自动缩放，防止写入失败

---

## 9. 产物与目录规范

### 9.1 核心产物

- `fig_<ts>.png`：内容图
- `layout_<ts>.png`：空框布局图
- `presentation_<ts>.pptx`：最终 PPT
- `diagram_<ts>.drawio`：结构导出文件

### 9.2 中间产物

- `layout_items/layout_*.png|svg|emf`
- `mineru_recursive/`, `mineru_sub_images/`
- `icons_raw/`, `icons/`
- `checkpoints/<node>.json`, `checkpoints/latest.json`

### 9.3 断点恢复语义

- `latest.json` 保存最近完成节点与 state 快照
- 恢复时可：
  - 自动从下一个节点继续
  - 或强制从指定节点重新跑（`--resume-from`）

---

## 10. 已知风险与改进建议

### 10.1 输入类型分支不完全一致

现状：
- `set_entry_node` 明确支持 `PDF/TEXT`
- `figure_layout_sam_node` 内存在 `input_type == "FIGURE"` 分支

风险：
- 分支语义易漂移，后续维护可能误解支持范围。

建议：
- 统一输入类型枚举，删除或文档化历史兼容分支。

### 10.2 文本字体硬编码

现状：
- `add_text_element` 中字体名为 `Comic Sans MS`。

风险：
- 在非 Windows 环境可能字体替换，版面不一致。

建议：
- 增加字体回退链和配置化字体策略。

### 10.3 坐标来源混用风险

现状：
- 部分模块返回归一化 bbox，部分返回像素 bbox。

风险：
- 若边界检查不充分会出现错位或元素不可见。

建议：
- 统一 `bbox_format` 字段并在入库前规范化。

### 10.4 多服务依赖导致稳定性受环境影响

现状：
- 依赖外部 API、SAM 服务、MinerU 服务、Inkscape 等。

风险：
- 任一依赖波动都会放大总体失败率。

建议：
- 增加健康检查与前置依赖自检脚本
- 增加关键步骤的重试与超时分级策略

---

## 附录 A：节点顺序（paper2fig_with_sam）

```text
_start_
 -> paper_idea_extractor
 -> figure_desc_generator
 -> figure_generator
 -> figure_layout_sam
 -> figure_mask_generator
 -> figure_icon_bg_remover
 -> figure_ppt_generator
 -> _end_
```

## 附录 B：脚本入口说明

入口脚本为：`script/run_paper2figure.py`。

脚本内说明文字仍写有 `run_paper2figure_with_sam.py`，属于注释命名遗留，不影响实际执行。

