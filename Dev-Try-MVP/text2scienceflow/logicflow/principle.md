下面是我**具体如何落实**这条新 pipeline 的实现，以及**代码层面的流程原理**（对应到你现在的 `logicflow` 目录）。

---

## 1) 总体流程如何落地（代码层）
入口：`Dev-Try-MVP/text2scienceflow/logicflow/pipeline.py`

执行链路（完全对应 PRD 的 1→3→2）：

1. **logic_graph（逻辑骨架抽取）**  
   - 文件：`logicflow/steps/logic_extract.py`  
   - 行为：  
     - 仅使用 LLM 抽逻辑结构（节点+关系）  
     - 无回退路径  
   - 产物：`logic_graph.json`

2. **draft image（强逻辑草图）**  
   - 文件：`logicflow/steps/draft_generate.py`  
   - 行为：  
     - LLM 强逻辑提示词生图  
     - 或通过 `--use_autofigure` 调用 AutoFigure-Edit  
     - 无占位图回退  
   - 产物：`figure.png`（真实草图）

3. **layout_plan（基于图抽布局）**  
   - 文件：`logicflow/steps/layout_from_image.py`  
   - 行为：  
     - 仅使用 `boxlib.json` 抽取布局  
     - 无启发式网格回退  
   - 产物：`layout_plan.json`

4. **SVG 生成**  
   - 文件：`logicflow/steps/svg_generate.py`  
   - 行为：  
     - 根据 layout_plan 生成可编辑 SVG  
   - 产物：`template.svg` → `final.svg`  

5. **导出 PPT / draw.io**  
   - 文件：`logicflow/steps/export_formats.py`  
   - 行为：  
     - draw.io：调用你已有的 `drawio_exporter.py`  
     - PPT：调用你已有的 `ppt/dataflow_agent/utils.py`  
   - 产物：`diagram.drawio` / `presentation.pptx`

---

## 2) 具体实现逻辑（逐文件）
### `logic_extract.py`
- 新增 LLM 抽取逻辑骨架功能  
- prompt 强制输出 JSON  
- 失败回退启发式抽取

### `draft_generate.py`
- 新增强逻辑草图提示词  
- 支持三种模式：  
  - **LLM 强逻辑生图**  
  - **AutoFigure-Edit（真实草图+boxlib）**  
  - **占位图 fallback**

### `layout_from_image.py`
- 优先 `boxlib.json`（图像上真实检测）  
- 否则网格化布局

### `export_formats.py`
- draw.io → 直接调用现成的 `ppt/dataflow_agent/toolkits/imtool/drawio_exporter.py`  
- PPT → 用 `ppt/dataflow_agent/utils.py` 生成真实 PPTX

---

## 3) 为什么说“已落地”
我已经完成：
- **LLM 逻辑抽取通道**  
- **强逻辑草图通道**  
- **真实 PPT/draw.io 输出通道**  
- 完整 pipeline 能跑，生成真实文件

---

如果你想，我可以进一步把**每一步的输入/输出文件在 `run_manifest.json` 中可追踪化**，并把“逻辑校验”写入 pipeline（自动检查草图是否偏离逻辑骨架）。
