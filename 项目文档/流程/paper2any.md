**流程原理**
核心是“**双层重建**”：

- **布局层**：用 SAM 把“空框模板图”切出结构框架，生成可编辑的布局（EMF 矢量框）。
- **内容层**：用 MinerU 从“完整图”解析文字/图片/表格元素，生成可编辑内容。
  最后在 PPT 里叠加：**布局层 EMF + 内容层元素**。

**阶段产出（逐步）**

1. paper_idea_extractor
   - 原理：从 PDF 抽取论文核心内容。
   - 产出：paper_idea（用于下游图描述生成）。
   - 记录：[paper_idea_extractor.json](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#)
2. figure_desc_generator
   - 原理：把 paper_idea 变成“英文图像描述（fig_desc）”。
   - 产出：fig_desc 文本。
   - 记录：[figure_desc_generator.json](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#)
3. figure_generator
   - 原理：用图像模型生成两张图：
     - **完整图**（有内容）
     - **空框模板图**（编辑成只剩布局）
   - 产出：
     - [fig_1770710791.png](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#)
     - [layout_1770710821.png](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#)
   - 记录：[figure_generator.json](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#)
4. figure_layout_sam
   - 原理：对 **空框模板图** 做 SAM 分割，得到布局框架与矢量 EMF。
   - 产出：
     - [*.emf](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#)
     - layout_items 列表（包含 bbox_px）
   - 记录：[figure_layout_sam.json](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#)
5. figure_mask_generator
   - 原理：对 **完整图** 做 MinerU 解析，得到内容层元素（text/image/table）。
   - 产出：
     - fig_mask（内容元素列表）
     - icons_raw/（内容层裁剪图）
     - MinerU 中间产物（JSON/MD/图像）
   - 记录：[figure_mask_generator.json](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#)
   - 你当前打开的中间文件之一：
     - [fig_1770710791.md](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#)
6. figure_icon_bg_remover
   - 原理：对内容层图像元素做抠图（RMBG）。
   - 产出：icons/（抠图后 PNG）
   - 记录：[figure_icon_bg_remover.json](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#)
7. figure_ppt_generator
   - 原理：把 **布局层 EMF** + **内容层 fig_mask** 叠加到 PPT。
   - 产出：最终 PPT。
   - 文件：[presentation_1770713236.pptx](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#)
   - 记录：[figure_ppt_generator.json](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#)

**这次运行的关键产物路径（汇总）**

- 运行根目录：Dev-Try-MVP/text2scienceflow/ppt/outputs/paper2figure/1770710089/
- 完整图：[fig_1770710791.png](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#)
- 模板图：[layout_1770710821.png](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#)
- SAM 布局 EMF：Dev-Try-MVP/text2scienceflow/ppt/outputs/paper2figure/1770710089/layout_items/
- MinerU 中间输出：Dev-Try-MVP/text2scienceflow/ppt/outputs/paper2figure/1770710089/mineru_recursive/
- PPT：[presentation_1770713236.pptx](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#)

如果你想，我可以把每个阶段的关键 JSON 直接读出来给你看关键字段（比如 fig_mask、layout_items、paper_idea）。

下面是 Dev-Try-MVP/text2scienceflow/ppt 这条子项目的**原理与流程**（重点讲 paper2figure 这条主线），按“架构 → 入口 → 节点 → 产出 → 关键状态”组织。

**整体原理（双层重建）**
核心思路：把“技术图”拆成 **布局层** 和 **内容层**，再在 PPT 里叠加。

- **布局层**：用 SAM 从“空框模板图”里提取框架结构，转成 EMF 矢量框。
- **内容层**：用 MinerU 从“完整图”里识别文本、图像、表格等元素，得到 bbox + 内容。
- 最后在 PPT 中叠加：**EMF 布局框 + 内容元素**。

**入口与工作流注册**

- 入口脚本：[run_paper2figure.py](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#)
  负责构建 Paper2FigureRequest + Paper2FigureState 并执行工作流。
- 工作流注册与调度：[__init__.py](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#)
  自动发现 [wf_*.py](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#)，注册到运行时 registry。

**主流程：paper2figure_with_sam（实际执行链）**
实现位置：[wf_paper2figure_with_sam.py](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#)

1. **paper_idea_extractor**
   从 PDF 中抽核心研究内容（paper idea）。
   产出：paper_idea 文本。
   Checkpoint：[paper_idea_extractor.json](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#)
2. **figure_desc_generator**
   把 paper_idea 变成**英文图像描述（fig_desc）**。
   产出：fig_desc 文本。
   Checkpoint：[figure_desc_generator.json](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#)
3. **figure_generator**
   文生图生成两张图：
   - **完整图**（包含内容）
   - **空框模板图**（去掉文字/内容，保留布局框架）
     产出：
   - [fig_.png](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#)
   - [layout_.png](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#)
     Checkpoint：[figure_generator.json](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#)
4. **figure_layout_sam**
   对模板图执行 SAM 分割，得到布局框。
   产出：
   - [*.png](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#)（布局小块）
   - [*.svg](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#)、[*.emf](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#)（矢量框）
   - state.layout_items（bbox + png/emf 路径）
     Checkpoint：[figure_layout_sam.json](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#)
5. **figure_mask_generator**
   对完整图执行 MinerU，解析内容元素。
   产出：
   - state.fig_mask（text/image/table 元素列表，含 bbox）
   - icons_raw/（内容层裁剪图）
   - mineru_recursive/（MinerU 的 JSON/MD/中间产物）
     Checkpoint：[figure_mask_generator.json](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#)
6. **figure_icon_bg_remover**
   对内容层图像元素做 RMBG 去背景（抠图）。
   产出：
   - icons/（抠图后的 PNG）
     Checkpoint：[figure_icon_bg_remover.json](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#)
7. **figure_ppt_generator**
   合成 PPT：
   - 第 1 页：布局 EMF + 内容层 text/image
   - 第 2 页：仅布局 EMF（调试框架）
   - 第 3 页：整图铺满（完整图）
     产出：[presentation_.pptx](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#)
     Checkpoint：[figure_ppt_generator.json](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#)

**关键数据结构**

- Paper2FigureRequest：控制输入类型、模型、端口、风格等
  定义：[state.py](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#)
- Paper2FigureState：运行时状态，承载 fig_desc、fig_mask、layout_items 等
  定义：[state.py](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#)



**输出目录结构**
以 .../ppt/outputs/paper2figure/<run_id>/ 为根：

- [fig_*.png](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#)：完整图
- [layout_*.png](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#)：模板图
- layout_items/：布局框 PNG/SVG/EMF
- mineru_recursive/：MinerU 中间产物
- icons_raw/、icons/：内容裁剪图与抠图结果
- checkpoints/：每个节点的断点文件
- [presentation_*.pptx](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#)：最终 PPT

**为什么要分“布局层 + 内容层”**

- 布局层（EMF）保证框架可编辑且不会糊。
- 内容层（文字/图像）来自解析后的元素，保持可编辑/可替换。
- 两层统一坐标系后叠加，PPT 的可编辑性最好。

**这条流程的关键依赖**

- 图像生成接口（UniAPI/SiliconFlow 等）
- SAM（本地/服务）
- MinerU（HTTP 或 CLI 回退）
- RMBG（背景抠图）

如果你要，我可以再按**某个节点**更深入拆，比如：

- figure_mask_generator 内部怎么把 MinerU 的 bbox 映射回整图坐标
- figure_ppt_generator 里 EMF 与文字/图片如何对齐到同一坐标系

---

---

