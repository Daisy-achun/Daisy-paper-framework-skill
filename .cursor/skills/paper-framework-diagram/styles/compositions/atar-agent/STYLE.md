# Composition: `atar-agent`

**轴：构图 only。** 默认配对 `looks/agent-panel`（一篇 Method 只此一套）。

Agent / multi-step tool reasoning（如 ATAR 类 Fig.1）。

## Composition

Inference band：Input → Policy loop (Think/Call/Observe) → Trajectories → Tool Bank  
可选底部：SFT / RL 训练条。

## Default look pairing

`looks/agent-panel` — 淡黄主面板 + 蓝/紫训练底栏。  
若用户要「另一种风格」，换 look（如 `sidebar-stage` / `stage-band-pastel`），不要只重排盒子。

## Forbidden

把纯网络轨或纯两阶段偏好训练硬套成 Agent 环；  
为凑「第二方案」改换无关 look（如硬套 `stage-band-pastel`）。
