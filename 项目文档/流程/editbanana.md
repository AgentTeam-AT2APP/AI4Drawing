下面是 [draw.io](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#)（目录名里是 draw.io(editbanana)）这条子项目的**原理流程**，按“目标 → 核心模块 → 主流程 → 关键产出”说明。

**目标（它干什么）**
把一张**不可编辑的流程图/结构图图片或 PDF**，还原成**可编辑的 DrawIO（diagrams.net）结构**，并可导出 PPTX/PNG。

**核心原理（分层解析 + 结构重建）**
它把图像拆成几类元素，再把它们组合成可编辑 XML：

1. 结构层（布局/形状）
   - 用分割模型定位矩形、箭头、容器、背景等。
2. 内容层（文本）
   - OCR 识别文字，结合版面坐标确定文本框位置。
3. 语义层（元素类型）
   - 根据形状、连线关系与文本位置，判断“这是节点、箭头、标题栏等”。
4. 合成层（XML/DrawIO）
   - 把所有元素写回 DrawIO XML，生成可编辑图。

**主流程（从输入到输出）**
入口脚本在 [main.py](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#)，整体管线是：

1. **输入准备**
   - 支持 PNG/JPG/PDF
   - 如果是 PDF，会先 rasterize 成图片
   - 可对输入图做尺度归一化、增强
2. **布局分割（SAM3 / segmentation）**
   - 提取主要结构块、容器、箭头
   - 输出 mask / bbox / 结构元素
3. **文字抽取（OCR）**
   - Azure OCR / Pix2Text / fallback
   - 产生文本块 + 位置
4. **元素识别与分类**
   - 结合形状与文本位置
   - 识别“节点/连线/容器/标题/图标”等
5. **XML 合并与修正**
   - 多个模块产出合并成 DrawIO XML
   - 解决元素层级、覆盖关系、连接关系
6. **导出**
   - .drawio / .xml
   - 可选导出 PNG / PPTX



**模块分工（核心文件）**

- [sam3_info_extractor.py](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#)
  做结构分割、获取候选布局元素
- [icon_picture_processor.py](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#)
  图标/图片裁剪与处理（可接 RMBG）
- [arrow_processor.py](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#)
  箭头识别与向量化
- [restorer.py](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#)
  OCR 聚合与文本修复
- [xml_merger.py](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#)
  把分散的元素整合成 DrawIO XML
- [main.py](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#)
  管线编排入口（参数、输入/输出路径）



**关键产出**

- **DrawIO XML / .drawio 文件**：可编辑结构图
- **中间图像/分割结果**：用于调试
- **PPTX/PNG**：导出结果



**一句话总结**
[draw.io](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#) 子项目是“**图像 → 分割 → OCR → 元素分类 → XML 合成**”的完整重建流程，目标是把不可编辑图片恢复成可编辑的 DrawIO 结构图。

如果你想，我可以进一步针对某个模块（比如 [sam3_info_extractor.py](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#) 或 [xml_merger.py](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#)）细讲它内部的算法和输入输出。