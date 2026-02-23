这些流程的设计目标是**把“难以直接编辑的图片”变成“可编辑的 PPT/draw.io”**。每一步都是为了解决一个具体问题：

---

**1) LLM 抽论文 → 生成图像提示词**  
目的：把论文内容变成“可视化结构描述”，让图像生成模型能画出一张结构化图。

---

**2) 先生成“带内容的图”**  
目的：拿到一张“完整内容图”，里面有文字、图标、箭头、模块块。  
后续 OCR/MinerU 才能从中识别出文字和小图标。

---

**3) 再生成“空框模版图”**  
目的：让 SAM 更稳定识别布局框架。  
如果直接对复杂内容图做分割，框会被文字/图标干扰，框架就不准。

---

**4) SAM 分割布局框（layout_items）**  
目的：得到清晰的**可编辑结构框架**（位置和大小），作为 PPT/draw.io 的“骨架”。

---

**5) MinerU/OCR 抽内容（fig_mask）**  
目的：从“带内容的图”里抽出**文字块和图片块**，作为内容层。  
如果整图只抽到少量内容，就**切成子图**再抽细节。

---

**6) 子图再解析 + 映射回整图**  
目的：补齐细节元素。  
子图解析能识别更多小字/小图标，再映射回整图坐标系。

---

**7) 去背景（icons）**  
目的：把图标背景抠除，让放进 PPT/draw.io 之后更干净、更像可编辑素材。

---

**8) 合成 PPT**  
目的：把“骨架框架 + 内容层”叠起来，生成一个能直接编辑的 PPT。

---

**9) 导出 draw.io**  
目的：生成**可编辑的矢量图文件**，便于后续自由调整。

---

总结一句话：  
**流程是为了“先建骨架，再填内容”，把图像转换成可编辑的结构化文件。**

---

----

**1) paper_idea_extractor**
**原理**：用 PDF 提取（PyPDF2 + fitz）拿到前几页的文字（标题/摘要/引言），再让 LLM 生成“论文核心内容摘要”（paper_idea）。
**为什么**：图像生成模型需要“结构化语义”，而不是整篇 PDF 原文。先压缩成关键信息，能让后续提示词更稳定。

**2) figure_desc_generator**
**原理**：LLM 把 paper_idea 改写成一个英文图像提示词（fig_desc），强调“科研绘图 + 多 panel + 标题 + 箭头流程”。
**为什么**：这一步把文本语义转成视觉结构，让图像生成模型产出“看起来像论文图”的整体布局。

**3) figure_generator**
**原理**：

- 先用文生图生成**带内容图**（fig_draft_path）
- 再用编辑模型生成**空框模板图**（fig_layout_path）
  **为什么**：
- 带内容图用于 OCR/MinerU 抽文字和图片
- 空框图用于 SAM 分割，减少文字干扰，提高布局框识别稳定性

**4) figure_layout_sam**
**原理**：对空框图使用 SAM 进行实例分割，得到每个框的 bbox。再把框转成 SVG/EMF。
**为什么**：

- SAM 专注“形状轮廓”，空框更容易分割
- EMF 是矢量格式，放进 PPT 不糊、可缩放
- layout_items 就是“可编辑框架骨架”



**5) figure_mask_generator**
**原理**：

- 对带内容图调用 MinerU/OCR 得到文字块/图片块 fig_mask
- 如果 MinerU 只返回很少元素，就用 SAM 的框切子图，再对子图做 MinerU，最后把子图坐标映射回整图
  **为什么**：
- 整图解析常常太粗
- 子图解析能更细致识别小字/小图标
- “映射回整图”保证位置正确

**6) figure_icon_bg_remover**
**原理**：对 fig_mask 中的 image/table 做抠图，输出到 icons
**为什么**：让图标透明化，PPT 或 draw.io 里叠加时更干净

**7) figure_ppt_generator**
**原理**：

- PPT 背景先放布局 EMF（骨架）
- 再叠文字/图片元素（内容层）
- 同时生成 EMF-only 调试页 + full PNG 调试页
  **为什么**：保证布局骨架位置稳定，再叠加内容；调试页方便排查坐标问题

**8) drawio_exporter**
**原理**：

- 把 layout_items 作为矩形框
- 把 fig_mask 里的文字/图片转成 draw.io 的 mxCell
- 图片用 base64 嵌入
  **为什么**：生成可编辑的矢量图（draw.io），用户可以二次编辑

**一句话总结**
流程核心思想是：
**先得到“结构骨架”（SAM），再补“内容层”（MinerU/OCR），最后合成可编辑格式（PPT/draw.io）。**

---

---

下面按你上条“技术原理”的 8 个步骤，**逐一对应到代码位置**（文件路径 + 关键函数/逻辑段落）：

---

**1) 内容抽取与语义生成（paper_idea_extractor）**  
- 入口脚本：`Dev-Try-MVP/text2scienceflow/ppt/script/run_paper2figure.py`  
  - `run_paper2figure_with_sam()`：启动 workflow  
- 具体节点：`Dev-Try-MVP/text2scienceflow/ppt/dataflow_agent/workflow/wf_paper2figure_with_sam.py`  
  - `paper_idea_extractor_node()`  
  - `_get_abstract_intro()`（pre_tool，PDF 抽取）

---

**2) 生成图像提示词（figure_desc_generator）**  
- `Dev-Try-MVP/text2scienceflow/ppt/dataflow_agent/workflow/wf_paper2figure_with_sam.py`  
  - `figure_desc_generator_node()`  
  - 读取 `paper_idea`，写入 `fig_desc`

---

**3) 生成“带内容图”与“空框模板图”（figure_generator）**  
- `Dev-Try-MVP/text2scienceflow/ppt/dataflow_agent/workflow/wf_paper2figure_with_sam.py`  
  - `figure_generator_node()`  
  - 写入 `fig_draft_path`、`fig_layout_path`

---

**4) SAM 布局分割（layout_items + EMF/SVG）**  
- `Dev-Try-MVP/text2scienceflow/ppt/dataflow_agent/workflow/wf_paper2figure_with_sam.py`  
  - `figure_layout_sam_node()`  
- SAM 工具与分割：  
  - `Dev-Try-MVP/text2scienceflow/ppt/dataflow_agent/toolkits/imtool/sam_tool.py`  
- SVG→EMF 转换：  
  - `Dev-Try-MVP/text2scienceflow/ppt/dataflow_agent/toolkits/imtool/mineru_tool.py`（`svg_to_emf`）

---

**5) MinerU/OCR 内容抽取（fig_mask）**  
- `Dev-Try-MVP/text2scienceflow/ppt/dataflow_agent/workflow/wf_paper2figure_with_sam.py`  
  - `figure_mask_generator_node()`  
  - 含“整图解析 + 子图二次解析 + 坐标映射”

---

**6) 抠图（figure_icon_bg_remover）**  
- `Dev-Try-MVP/text2scienceflow/ppt/dataflow_agent/workflow/wf_paper2figure_with_sam.py`  
  - `figure_icon_bg_remover_node()`  
- 抠图工具：  
  - `Dev-Try-MVP/text2scienceflow/ppt/dataflow_agent/toolkits/imtool/bg_tool.py`

---

**7) PPT 合成（figure_ppt_generator）**  
- `Dev-Try-MVP/text2scienceflow/ppt/dataflow_agent/workflow/wf_paper2figure_with_sam.py`  
  - `figure_ppt_generation_node()`  
- 坐标/文本/图片添加：  
  - `Dev-Try-MVP/text2scienceflow/ppt/dataflow_agent/utils.py`  
    - `add_text_element()`  
    - `add_image_element()`  
    - `pixels_to_inches()`

---

**8) draw.io 导出（drawio_exporter）**  
- `Dev-Try-MVP/text2scienceflow/ppt/dataflow_agent/toolkits/imtool/drawio_exporter.py`  
  - `export_drawio()`  
- 调用位置：  
  - `Dev-Try-MVP/text2scienceflow/ppt/dataflow_agent/workflow/wf_paper2figure_with_sam.py`  
    - `figure_ppt_generation_node()` 内部调用
