- 下面是 **AutoFigure‑Edit** 的具体原理，按它的真实流程与代码实现展开，并与你的“文本→草图”描述对齐。核心代码在  
  `Dev-Try-MVP/text2scienceflow/AutoFigure-Edit/autofigure2.py`。

  ---

  ````
  
  ## 3. ASCII 数据流图
  
  ```text
  ┌──────────────────────────────────────────────────────────────────────┐
  │ Input                                                               │
  │ method_text + provider/api_key + SAM backend + optional reference   │
  └──────────────────────────────────────────────────────────────────────┘
                                 │
                                 ▼
                    ┌─────────────────────────────┐
                    │ Step 1: LLM Image Generation│
                    │ generate_figure_from_method │
                    └──────────────┬──────────────┘
                                   │
                                   ▼
                         outputs/*/figure.png
                                   │
                                   ▼
                    ┌─────────────────────────────┐
                    │ Step 2: SAM3 Segmentation   │
                    │ segment_with_sam3           │
                    └──────────────┬──────────────┘
                                   │
                   ┌───────────────┴────────────────┐
                   ▼                                ▼
          outputs/*/samed.png              outputs/*/boxlib.json
                   │                                │
                   └───────────────┬────────────────┘
                                   ▼
                    ┌─────────────────────────────┐
                    │ Step 3: Crop + RMBG2        │
                    │ crop_and_remove_background   │
                    └──────────────┬──────────────┘
                                   │
                                   ▼
                        outputs/*/icons/icon_*.png
                        outputs/*/icons/*_nobg.png
                                   │
                                   ▼
                    ┌─────────────────────────────┐
                    │ Step 4: SVG Template Gen     │
                    │ generate_svg_template        │
                    └──────────────┬──────────────┘
                                   │
                                   ▼
                         outputs/*/template.svg
                                   │
                                   ▼
                    ┌─────────────────────────────┐
                    │ Step 4.6: SVG Optimization  │
                    │ optimize_svg_with_llm       │
                    └──────────────┬──────────────┘
                                   │
                                   ▼
                   outputs/*/optimized_template.svg
                                   │
                                   ▼
                    ┌─────────────────────────────┐
                    │ Step 4.7 + 5: Align + Replace│
                    │ get_svg_dimensions + replace  │
                    └──────────────┬──────────────┘
                                   │
                                   ▼
                           outputs/*/final.svg
  ```
  
  Web 模式附加数据流：
  
  ```text
  Browser ──POST /api/run──> FastAPI(server.py) ──subprocess──> autofigure2.py
     ▲                                 │                                │
     │                                 └──SSE /api/events/{job_id}<────┘
     │                                                   │
     └──GET /api/artifacts/{job_id}/... <──────────── artifacts scan
  ```
  
  ---
  
  ````
  
  
  
  # 总体目标
  
  **把 method text → 可编辑 SVG**。  
  不是“画一张好看的图”，而是**把文本结构投影为视觉结构**，再逐步把图像元素替换为结构化 SVG。

  ---

  # 1) 文本 → 草图（`figure.png`）
  **你的理解完全正确**：这是“语言结构 → 空间结构”的投影。
  
  **代码位置**
  
  - `autofigure2.py` 顶部注释与流程说明  
  - 实际调用：`call_llm_image_generation(...)`（图像生成 LLM）
  
  **做法**
  
  - 读取 `method text`，构造提示词  
  - LLM 生成学术风格草图（`figure.png`）
  
  **映射逻辑**
  - 顺序 → 左→右 / 上→下  
  - 依赖 → 箭头  
  - 模块 → 方框/图标  
  - 重点 → 大框/居中  
  这一步不追求细节可编辑，只追求“结构合理”。
  
  ---
  
  # 2) SAM3 分割 → `samed.png` + `boxlib.json`
  **目标**：定位草图里的“图标/可替换元素区域”，并打上编号标签。
  
  **代码位置**
  - `segment_with_sam3(...)`  
    `autofigure2.py` 中 **“步骤二”** 函数
  
  **具体做法**
  
  - SAM3 用多个 prompt（如 icon/diagram/arrow）检测  
  - 合并重叠框（`merge_threshold`）  
  - 在原图上画灰底黑框 + 标签 `<AF>01` …  
  - 保存：  
    - `samed.png`（可视化标记）  
    - `boxlib.json`（坐标 + prompt 来源）
  
  ---
  
  # 3) 裁切 + 去背景（RMBG‑2.0）
  **目标**：从原图裁切图标并透明化，为后续插入 SVG 做准备。
  
  **代码位置**
  - `crop_and_remove_background(...)`  
  - `BriaRMBG2Remover` 类
  
  **产物**
  - `icons/icon_AF01.png`  
  - `icons/icon_AF01_nobg.png`
  
  ---
  
  # 4) 生成 SVG 模板（`template.svg`）
  **目标**：生成结构化 SVG “骨架”，占位符位置与 SAM 框一致。
  
  **代码位置**
  - `generate_svg_template(...)`
  
  **关键逻辑**
  - 输入：`figure.png` + `samed.png` + `boxlib.json`  
  - LLM 输出 SVG，要求：
    - viewBox 与原图一致  
    - 占位符 style 与 `samed.png` 标签一致  
    - 每个占位符是 `<g id="AF01">…</g>`
  
  **可选优化**
  - `check_and_fix_svg(...)` 修复语法  
  - `optimize_svg_with_llm(...)` 迭代微调位置（`optimize_iterations`）
  
  ---
  
  # 5) 图标替换 → `final.svg`
  **目标**：把 SVG 模板里的灰色占位符，替换成真实透明图标。
  
  **代码位置**
  - `replace_icons_in_svg(...)` / `apply_icons_to_svg(...)`  
  （在 `autofigure2.py` 中步骤 5 相关函数）
  
  **原理**
  - 通过 `<g id="AF01">` 与 `icon_AF01_nobg.png` 对应  
  - 坐标对齐：基于 `figure.png` 尺寸与 SVG 尺寸计算缩放因子
  
  ---
  
  # 小结（一句话）
  **AutoFigure‑Edit 是“图像结构化”的逆过程**：  
  先生成草图 → 分割成结构单元 → 生成占位符 SVG → 把真实图标替换进去，得到可编辑矢量图。
  
  ---
  
  如果你需要，我可以**逐段标出函数行号**，或按你的“强逻辑文本”风格写一个“流程文字模板”。