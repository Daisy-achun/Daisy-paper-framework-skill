---
name: CV paper architecture diagram
description: >-
  Use when drawing or regenerating a publication-ready CV/ML paper figure
  (framework overview or network architecture) in CVPR/ICCV/NeurIPS
  style—multi-panel pastels, real thumbnails, tensor cuboids, attention maps,
  prompt banks, losses, exploded modules—from Method text or a reference figure.
---
# CV paper architecture diagram

Produce a **top-venue** figure (CVPR / ICCV / NeurIPS / TPAMI), not a bare flowchart.

**Gold-standard motifs** (study these patterns; do not copy proprietary art):
- Multi-stage **framework cards** (inference loop + SFT + RL; real crops / heatmaps / JSON answers)
- Dense **network pipelines** (dual encoders → alignment with sim matrices → interaction → task heads + side MGCA inset)
- **Prompt / CLIP-style** systems (frozen❄ / trainable🔥 layers, cosine `C` nodes, real/fake prompt repositories, PFM flow with distribution plots, PWCL pull–push inset)

Prefer **programmatic SVG/PDF**. Use an image model only for photo / heatmap / distribution insets, then composite into SVG.

## Figure types

| Type | When | Layout cue |
|------|------|------------|
| **A. Framework overview** | Agent / multi-stage training | 2–3 pastel region cards; top = inference with real example trajectory |
| **B. Network architecture** | Modules, tensors, losses | L→R rail; dashed groups; **right or bottom exploded inset** for the novel block |
| **C. Prompt / contrastive system** | Prompt banks, CLIP heads, flow modules | Outer rounded canvas; top classification rail; mid prompt repos; bottom-left PFM zoom; bottom-right contrastive sketch |
| **A+B / B+C** | Full method | Stack panels; share one legend |

## What “顶会图” requires

1. **Concrete chips** — real input thumbnails, attn/sim heatmaps, distribution contours, JSON / short text bubbles.
2. **Named math** — `ε_V`, `ε_mm`, `ℒ_·`, `X_cls`, `φ^g`, MatMul→Scale→Softmax, cosine `C`, margin.
3. **Region cards** — cream / blue / lavender / mint / soft-gray outer shell; dashed sub-boxes.
4. **Tensor / token language** — cuboids, `i_pat`/`i_cls`, prompt slots `1…L`.
5. **Trainable vs frozen** — flame 🔥 vs snowflake ❄ (or red/blue badges) on encoders / LoRA / PWCL layers.
6. **Op legend** — `+` sum, `C` cosine, `×` mul; place once top-right.
7. **Hero module** — one peach/pink novel block + dashed leader to inset (MGCA / PFM / PWCL).
8. **Dual streams** when Method has image+text — separate encoders, meet at ⊕ or shared head.
9. **Soft density** — packed, grid-aligned, gutters ≥ 8 px; optional `rgba(0,0,0,.06)` card shadow only.

## Visual system

| Role | Fill | Stroke |
|------|------|--------|
| Vision / processing | `#D6E6F5` | `#5B7A9D` |
| Text / LLM | `#D9E8F8` | `#5B7A9D` |
| Novel / heads / fake bank | `#F7D6C8` / `#F5C6C8` | `#C48B6A` / `#C47A8A` |
| Real bank / positive | `#D8F0D8` | `#5A9A5A` |
| Encoder trapezoid | `#C8D9EC` | `#5B7A9D` |
| Region: cream / blue / lavender / mint / shell | `#FFF6E0` / `#EAF2FB` / `#F0EAF8` / `#E7F2E9` / `#F2F3F5` | matching muted |
| Canvas | `#FFFFFF` | — |

Arrows: main `#4A6FA5`; dashed gray for zoom/contains. Fonts: Helvetica/Inter; title 12–14; body 9–11; math italic.

## Layout recipes

**Type B**
```
[photo|captions] → [ε_V|ε_T] → [LMA: sim mats + ℒ] → [ε_mm (Self-Attn, Novel*, FFN) ⊕] → [heads] → losses
                                                      └- dashed → [Novel inset: QKV, Attn vs GT, ℒ]
```

**Type C**
```
[img] → [Encoder: frozen 0–11 | 🔥 PWCL+LoRA 12–23] → X_cls --C--> avg → Real|Fake
        └→ PPM: X_g/cls/r/f → PFM → φ → ⊕ Real/Fake Prompt Repos → frozen Text Enc → emb
Bottom: [PFM: Linear/Softplus stack → simple dist → MC sample → Φ_0…Φ_K → complex dist]
        [PWCL: patches; pull close / push far; margin]
```

**Type A** — cream inference (Think→Tool→Obs + tools + trajectory), blue SFT, lavender RL rewards.

## Workflow

1. Classify A / B / C from Method (or user reference PNGs).
2. Structure sheet: stages, roles, tensors, losses, insets needed (photo, heatmap, repo slots, dist plot).
3. Wireframe region cards → rail → insets (~28% width for side zoom).
4. Draw SVG with exact hex; composite raster insets if needed.
5. Legend + caption; export SVG + PNG @ ≥2×.
6. **Hard QA**
   - [ ] Not an empty-box PPT flowchart
   - [ ] ≥1 concrete visual chip when Method allows
   - [ ] Novel block has dashed inset
   - [ ] Frozen/trainable marked if Method says so
   - [ ] Losses/symbols match Method — no invented modules
   - [ ] Pastels only; no neon / heavy 3D

## Anti-patterns

Equal-weight empty rects; no tensors/losses/examples; peach everywhere; rainbow arrows; one-shot whole-figure diffusion as final art.

## Delivery

SVG + PNG + one paper-style caption line.
