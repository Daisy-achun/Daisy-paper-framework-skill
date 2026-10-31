---
name: CV paper architecture diagram
description: >-
  Use when drawing or regenerating a publication-ready network architecture
  figure for a CV/ML paper (CVPR, ICCV, TPAMI style), from a Method description
  or module breakdown.
---
# CV paper architecture diagram

Produce a **CVPR/ICCV/TPAMI-quality** network architecture figure from Method text. Prefer **programmatic SVG** (or PDF) over a freehand image model so alignment, fonts, and colors stay exact; use an image model only as a last resort, then redraw critical parts in SVG if needed.

## Inputs

Ask only for what is missing:

1. **Method text** (required) — Method section or module list with data flow.
2. **Scope** — full pipeline, one module zoom, or both (default: full + 1–2 key zooms).
3. **Canonical names** — paper’s module / tensor names if known.
4. **Aspect** — single-column (~\linewidth) or double-column / full page width.
5. **Format** — default: **SVG + 300–600 dpi PNG** (white background).

## Design principles (what makes the figure “look published”)

1. **One glance story:** a reader should read Input → … → Output left-to-right in under 3 seconds.
2. **Hierarchy, not wallpaper:** main path = large rounded rects; internals = smaller nested panels; never equal visual weight for every box.
3. **Fewer boxes, clearer ops:** merge trivial 1×1 / reshape steps into labeled arrows; keep only semantically named stages.
4. **Consistent rhythm:** identical block height on the main rail; equal gutters; shared corner radius; shared stroke weight.
5. **Typography that prints:** sans (e.g. Helvetica / Inter / Source Sans); main labels 9–11 pt equivalent; small captions 7–8 pt; never overlapping strokes.
6. **Color = role, not decoration:** same role → same fill everywhere; reserve peach only for “special” modules called out in the Method.

## Visual system (strict)

| Role | Fill | Stroke |
|------|------|--------|
| Processing / conv / MLP | `#D0E0F0` | `#5B7A9D` 1–1.25 px |
| Attention / gated / novel module | `#FAD7C5` | `#C48B6A` 1–1.25 px |
| Backbone / shared trunk | `#E8EEE8` or `#E6E6E6` | `#7A8A7A` |
| Input / output / data | `#F7F7F7` | `#999999` |
| Canvas | `#FFFFFF` | — |
| Arrows, op circles, dashed leaders | — | `#222222` |

- Flat 2D only: no drop shadows, bevels, gradients, glow, or photoreal 3D.
- Tensors: isometric **flat-shaded** cubes *or* patch stacks — one convention per figure.
- Ops: small circles with `+` / `×` / `C` (concat); aligned on arrow midpoints.
- Arrows: thin, Manhattan or straight; arrowheads small and uniform.
- Exploded modules: dashed leader from a main-rail block to a **rounded inset** below or above; inset has a light `#F0F0F0` panel background and its own mini L→R flow.
- Optional legend (bottom-left): 3–5 swatches max, only if color roles are non-obvious.

## Layout recipe

```
[ Input ] → [ Backbone … ] → [ Key module* ] → [ Head ] → [ Output ]
                              |
                              +···· dashed ····> [ Exploded inset: internal L→R ]
```

- Main rail on one horizontal baseline; vertical offsets only for skip connections (draw as thin arcs or Manhattan U-turns behind the rail).
- Skip / residual: lighter stroke (`#888`) so they don’t compete with the main path.
- Width budget: aim for ≤ 8 main-rail stages; if more, group into super-blocks and explode the dense ones.

## Workflow

1. **Structure sheet (text first)**  
   List stages: `name | role(processing|attention|backbone|io) | inputs→outputs | needs_explode?`.  
   Drop any step that doesn’t change the story.

2. **Wireframe**  
   Place main-rail boxes on a grid (e.g. 8 px or 0.25 cm). Mark inset anchors. Confirm L→R story.

3. **Draw (prefer SVG)**  
   Implement with SVG/HTML/CSS, matplotlib FancyBbox, or Graphviz→SVG — whatever keeps **exact hex colors and grid snap**.  
   Round corners ~6–8 px; pad text inside boxes; center labels.

4. **Polish pass**  
   - Align centers of stacked arrows  
   - Equal spacing between main blocks  
   - Crop whitespace but keep ≥ margin for journal crop  
   - Check B&W photocopy: roles still separable via stroke/label, not only hue

5. **Export**  
   - `figure-architecture.svg` (editable)  
   - `figure-architecture.png` @ ≥ 2× / 300 dpi, white bg, no JPEG artifacts  
   - Optional PDF for camera-ready

6. **Hard QA (fail any → fix before send)**  
   - [ ] Invented modules? (must match Method)  
   - [ ] Neon / shadow / 3D chrome?  
   - [ ] Main path unreadable or zigzagging without reason?  
   - [ ] Overlapping text or arrows through labels?  
   - [ ] Peach used on ordinary conv blocks?  
   - [ ] Inset missing dashed leader?  
   - [ ] Files attached + one-line caption of stages drawn

## Image-model fallback (only if SVG path blocked)

Use this brief, then **trace or rebuild** messy parts in SVG:

> Scientific architecture diagram, CVPR style, flat 2D vector, white background, Morandi pastels only (#D0E0F0 processing, #FAD7C5 attention, pale gray-green backbone). Strict left-to-right pipeline, grid-aligned rounded rectangles, thin black Manhattan arrows, small +/× circles, isometric flat tensor cubes, dashed leaders to exploded module inset below, sparse labels, high print contrast, no shadows no 3D bevel no photorealism, uncluttered, publication figure.
>
> Technical content:
> (paste structured stage list + Method excerpt)

Negative cues to include: `3D render, glossy, neon, drop shadow, cluttered, watermark, screenshot UI, handwritten`.

## Delivery

Return the figure files and a short caption, e.g.  
`Fig. X. Overview of … (blue: processing; peach: attention). Inset: …`

Do not invent architecture; do not ship a cluttered or non-grid draft.
