# 本仓库金标准示例（优先照抄）

新论文画 Fig.1 时：**先打开下面文件，复制版式与色板，只改 Method 里的模块名/箭头/公式。**  
不要从零发明布局，也不要每次重新「学死」8 look 路由。

## 示例 A · 奶油 Agent 壳（默认首选）

| 产物 | 路径 |
|------|------|
| 可编辑 PPTX | `figures/tool_aware_vlm_grpo_framework_editable.pptx` |
| PNG / SVG | `figures/tool_aware_vlm_grpo_framework.png` / `.svg` |
| 渲染脚本 | `scripts/render_tool_aware_framework_fig.py` |

**长相：** 上奶油推理壳 + **竖向 peach Policy** + 中间轨迹卡 + 右侧蓝 Tool Bank；底栏蓝 SFT + 紫 GRPO。  
**适用：** Agent / Tool / 多轮轨迹 / SFT→RL 类 Method（如 Band-Routing、ATAR、RoT）。

**照抄做法：** 复制脚本 → 改标题与框内文字/芯片 → 重渲 SVG/PNG/PPTX。坐标与色板尽量不动。

## 示例 B · 同构另一套成图（同语法可复用）

| 产物 | 路径 |
|------|------|
| PPTX / PNG / SVG | `figures/atar_framework_editable.pptx` 等 |
| 脚本 | `scripts/render_atar_framework_fig.py` |

与示例 A **同一套 agent-panel 语法**（已是「照抄 A 再换 ATAR 标签」）。新 Agent 论文优先以 **A 的脚本/PPT** 为母版；B 说明「换论文只需换文案」。

## 非 Agent 管线

若 Method 是纯 L→R 网络/系统轨（无 Tool 环），再用 `looks/morandi-pipeline`；仍可参考 A 的字号、圆角、箭头色 `#4A6FA5`，不必另起炉灶。

## 禁止

- 有示例 A/B 却重画成稀疏横条流水线  
- 为「遵守路由文档」拒绝直接复制 PPT/脚本  
- 每次新论文都重新辩论 8 look（有示例就先抄）
