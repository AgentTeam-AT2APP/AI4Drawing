**总览：把“方法文本”→“可编辑 SVG 图”**
核心是 4 条链路：
LLM 生图 → SAM3 分割 → LLM 结构化 SVG → 图标替换合成

------

**1) 文本→草图（figure.png）**
输入是 paper 的 method text

- LLM 根据方法内容生成“论文风格示意图”

本质：把“语言结构”投影到“视觉布局”

1.method text 里其实包含了：

- **流程顺序**（先…再…最后…）
- **模块关系**（A 输出给 B）
- **数据/对象类型**（输入/模型/结果）

2.LLM 生成草图时，会把这些语言结构 **映射为json结构化文本**：

- 顺序 → 线性/分层流程（左→右 / 上→下）
- 依赖 → 箭头连接
- 模块 → 图标或方框
- 重要步骤 → 更大的图形或中心位置

3.做 **文本结构→空间结构** 的投影，画出一个逻辑图

- 目的是得到一个 **布局与语义一致的视觉草图**。
  产物：[figure.png](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#)

------

**2) SAM3 分割（samed.png + boxlib.json）**
在 [figure.png](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#) 上识别“图标/组件/人物/箭头等可替换元素”

- SAM3 根据 prompt 做检测并输出多个候选框
- 代码会把多个 prompt 的框合并（IoU 规则）
- 同时生成可视化的 [samed.png](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#)（灰色框+编号）
- 以及结构化 [boxlib.json](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#)（每个框的坐标、分数、编号）
  产物：
- [samed.png](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#)（带编号的可视化 mask）
- [boxlib.json](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#)（结构数据）

**“视觉元素 → 结构化坐标”的抽取**

后面生成 SVG 时，我们需要一个 **清晰的结构模板**（占位框），才能把这些局部元素替换成独立图标。

------

**3) 裁切图标 + 去背景（icons/）**
根据 [boxlib.json](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#) 从 [figure.png](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#) 裁出每个小图标：

- [icon_AFxx.png](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#)：原始裁切
- [icon_AFxx_nobg.png](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#)：去背景后的透明图标（如果 RMBG 模型可用）
  产物：icons/ 文件夹
  （你这次没有 HF 权限，所以走了“不过背景”的降级路径）

------

**4) 生成 SVG 模板（template.svg）**
把 [figure.png + samed.png + boxlib.json](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#) 输入到 LLM：

- 让模型输出一个 **结构化 SVG 模板**
- 模板里每个图标位置用灰色占位框+编号 <AF>xx
- 这样后续可以一一替换成真实图标
  产物：[template.svg](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#)

------

**5) SVG 优化（optimized_template.svg）**
可选步骤：

- LLM 再对 SVG 进行线条、布局、对齐优化
  产物：[optimized_template.svg](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#)
  （你当前设置优化次数=0，所以这个文件大多等于 template）

------

**6) 图标替换合成（final.svg）**
核心：

- 读取 [optimized_template.svg](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#)
- 用 [icon_AFxx_nobg.png](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#) 替换对应占位框
- 生成最终“可编辑 SVG”
  产物：[final.svg](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#)

------

**最终效果**

- [final.svg](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#) 可直接编辑（文本/图标/布局都可改）
- [optimized_template.svg](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#) 是结构骨架
- icons/ 是可替换素材库
- [boxlib.json](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#) 保存所有布局坐标与映射关系

------

**你这次的实际运行产物**

- [figure.png](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#)：LLM 生成草图
- [samed.png + boxlib.json](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#)：SAM3 分割结果
- icons/：裁切图标
- [final.svg](https://file+.vscode-resource.vscode-cdn.net/Users/oujiazhan/.vscode/extensions/openai.chatgpt-0.4.71-darwin-x64/webview/#)：最终输出