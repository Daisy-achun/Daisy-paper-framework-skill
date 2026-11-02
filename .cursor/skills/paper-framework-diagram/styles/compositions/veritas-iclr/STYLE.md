# Composition: `veritas-iclr`

**轴：构图 only。** 默认观感 `looks/sample-card-iclr`；备选 `stage-band-pastel`。

**Canonical ref:** [`refs_real/04_samplecard_veritas.png`](../../refs_real/04_samplecard_veritas.png) / Tan et al. ICLR 2026 Fig.3。

## Composition

```
┌─ Stage 1 Cold-Start (top band) ─────────────────────────────┐
│ D1 sample cards → Base→Inject L1→Initial Policy             │
│                  → D2 MiPO (reject/prefer) → Align L2 → Cold │
└─────────────────────────────────────────────────────────────┘
┌─ Stage 2 P-GRPO (bottom band) ──────────────────────────────┐
│ D3 + cold π → Online o1…oG → Group → Incent L3 → Veritas    │
│                              ↘ dashed Reward panel (right)   │
└─────────────────────────────────────────────────────────────┘
```

## Visual grammar

- Soft gray stage shells；训练步用 **mint green**；策略/结果用 **warm peach**；样本卡用 **dashed** 边框。
- 真实人脸 / 论文裁切作 chip；模型与人用 **2D 产品插画图标**（见 `references/icon-generation.md`）。
- 标签轨迹写成 `<fast> <reasoning> <answer>` 等，planning/reflection 可用蓝色强调。
- ✓ / ✗ 标对错；🔥 标可训损失；不要笑脸 emoji 人。
- 字体：圆润无衬线（实现可用 Helvetica；观感贴近论文手绘风时可加备注）。

## Required assets

- `faces`：≥2 张真实人脸裁切（优先论文 PDF）
- `icons`：base_model、cold_started、veritas、human_eval、human_annotation
- 可选：半自动标注工具 logo（仅当论文图有且可合法裁切）

## Forbidden

- Agent 环 + Tool Bank 套到本 pack
- 整页同一 peach 卡片墙、无样本卡
- 笑脸占位；PPT 与 PNG 两套不同构图

## Same-source

`veritas_fig/layout/veritas_fig1_layout.py` 为唯一布局源。

```bash
python veritas_fig/scripts/render_from_layout.py
```

→ `figures/veritas_framework.svg` → `.png`；PPTX 原生页 + PNG 校对页同源。
