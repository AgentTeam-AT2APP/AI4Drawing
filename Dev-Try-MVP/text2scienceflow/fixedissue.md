**问题排查与修复记录**

**1. fig_mask 结果为 0（内容层为空）**
问题现象
fig_mask 为空，PPT 只有布局 EMF，内容层文字/图片缺失。

根因
子图二次 MinerU 解析返回的 bbox 实际是像素坐标，但代码把它当成归一化坐标 [0,1] 并强制 clamp，导致所有 bbox 退化为 0 面积，最终 fig_mask 被过滤为空。

修复方法
在子图解析逻辑中增加“像素/归一化坐标”判定：
- 若 bbox 值域 <= 1.5，视为归一化，按子图尺寸换算为像素。
- 否则直接按像素坐标使用，并在子图范围内 clamp。

修改位置
`Dev-Try-MVP/text2scienceflow/ppt/dataflow_agent/workflow/wf_paper2figure_with_sam.py`

验证结果
基于已有 run 的子图输出（mineru_sub_images），离线映射得到：
fig_mask 由 0 增长为 38（文本 16，图片 22），说明坐标恢复后内容层可以正常生成。

**2. draw.io 导出不可编辑**
问题现象
生成的 draw.io 文件打开后不可编辑。

根因
DrawIO 格式要求 diagram 内文本为 mxGraphModel 的 XML 字符串；此前直接序列化 mxfile 导致 diagram 内容结构不符合 draw.io 解析。

修复方法
导出时将 mxGraphModel 作为 diagram 的文本内容输出，并设置 `compressed=false`，保证 draw.io 能正确解析为可编辑图层。

修改位置
`Dev-Try-MVP/text2scienceflow/ppt/dataflow_agent/toolkits/imtool/drawio_exporter.py`
