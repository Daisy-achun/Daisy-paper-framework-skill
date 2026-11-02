# Composition: `agent-loop`

**轴：构图 only。** 默认配对 `looks/agent-panel`（一篇 Method 只此一套）。

控制环 / 多步工具调用推理。

## Composition

Inference band：Input → Policy loop (Think/Call/Observe) → Trajectories → Tool Bank  
可选底部：SFT / RL 训练条。

## Default look pairing

`looks/agent-panel` — 淡黄主面板 + **右侧 Tools 浮层** + 蓝/紫训练底栏  
（示意：`styles/refs_real/swatches/agent_cream_panel.png`）。  
密度默认 **dense**；仅当用户要求少字/①→⑤主链时用 sparse 变体（仍保留奶油壳配色）。  
若用户要换气质，换 look（如 `dual-modality-gradient` / `stage-band-pastel`），不要只重排盒子。

## Forbidden

把纯网络轨或纯两阶段训练硬套成控制环；  
把 dense cream 参考压成无奶油壳的稀疏灰白条；  
为凑多样性改换无关 look。
