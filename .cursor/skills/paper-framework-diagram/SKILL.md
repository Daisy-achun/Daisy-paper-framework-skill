---
name: paper-framework-diagram
description: >-
  Draw publication-ready CV/ML paper framework, pipeline, and architecture
  figures (论文流程图 / Fig.1 / method diagram). Use for any request to draw,
  redraw, polish, or export such figures. Enforces top-venue visual grammar
  from real top-venue refs: large readable type, no text/image overlap, true
  math subscripts, accurate flowchart chips, editable PPTX — not low-quality
  demos or flattened screenshots. Composition follows the Method and the
  user's refs; do not force any single paper's layout (e.g. ATAR).
---

# Paper framework / pipeline diagram

## When to use

Trigger on: 论文流程图, pipeline/architecture/framework figure, Fig.1 method
diagram, agent loop, tool bank, SFT/GRPO training figure, or polish of an
existing paper figure/PPTX.

Also follow this skill when another architecture-diagram skill is present;
**prefer this skill’s quality gates** if they conflict with demo SVGs.

## Absolute priorities (read first)

1. **Faithful to Method** — no invented modules, losses, datasets, or numbers.
2. **Readable at paper scale** — type hierarchy large; hard floor ≥10pt.
3. **Layout integrity** — no text/image overlap; no text outside boxes.
4. **True math** — `R_task` style ASCII is banned for symbols; use real subscripts.
5. **Editable deliverable** — native PPTX shapes + SVG vector; never “PPTX =
   one pasted PNG” as the master.
6. **Learn from the user’s real top-venue refs**, not misplaced GitHub demos.

---

## Reference policy

| Source | Use? |
|--------|------|
| User-attached paper figures / `figures/refs_real/` | **Yes — primary** |
| Prior good exports in this project | Yes — keep style continuity |
| Daisy / GitHub `examples/*.svg` demos | Only if user has no better refs; treat as weak fallback |
| One-shot AI “concept boards” | Optional exploration only; **never** final technical figure |

If the user says a repo’s examples are wrong, **discard them immediately** and
rebuild from their supplied figures.

Canonical style refs when available: whatever the user placed under
`figures/refs_real/` (or attached). Treat each as a **style sample**, not a
layout template to copy for every paper.

---

## Why top-venue figures look good (shared grammar)

Apply all of these; they are the common advantages of the user’s refs:

1. **Clear type hierarchy** — Fig title ≫ panel title ≫ module title ≫ body.
   Dense 7–8pt walls are banned.
2. **Fewer words, larger size** — shorten labels so type can grow. Prefer
   `go_high` over a sentence inside a card.
3. **Soft pastel stage shells** — one fill per major panel:
   cream/yellow = inference; blue = SFT; lavender/peach = RL/GRPO;
   mint/green = tools / novel inset.
4. **One peach/coral hero** — novel module once, stronger stroke; details in
   inset or dashed leader — not peach everywhere.
5. **Concrete chips** — input crop, attention/ELA/residual maps, JSON answer
   bubbles. Chips have borders; **no text baked into the image**; labels outside.
6. **Consistent color roles** across the whole figure (route vs tool vs
   observe / real vs fake / trainable vs frozen).
7. **Sparse 🔥 / ❄ / ⚙** with a single top-right legend.
8. **Concrete examples when they help** — domain paths, sample I/O, or
   short trajectories only if the Method is agentic / multi-step; skip if
   the figure is a pure network rail or loss diagram.
9. **Training stages when present** — if the Method has SFT/RL/GRPO, use
   separate colored panels with reward/group samples as needed — not a
   formula-only strip. Omit this block when the figure is inference-only.
10. **Clean connectors** — solid = data flow; dashed = optional / inset;
    operators (⊕, C) as clear circles.

---

## Typography scale (mandatory)

Canvas ≈ **1400×760–780** or PPT **13.3″ × 7.5″**:

| Role | Size (pt) | Weight |
|------|-----------|--------|
| Fig. title | 17–18 | Bold |
| Panel `(a)(b)` | 14–15 | Bold |
| Module title | 13–14 | Bold |
| Primary body / actions | 11–12 | Reg/Bold |
| Secondary / legend | 10–11 | Regular |
| **Hard floor** | **≥10** | — |

If it does not fit at ≥10pt: **cut words**, widen the box, or move detail to
an inset — **never** shrink below the floor.

Font: Helvetica / Arial only. Italic for math identifiers.

### Math & subscripts (mandatory)

| Wrong | Right |
|-------|--------|
| `R_task`, `R_route` as plain text | \(R_{\mathrm{task}}\), \(R_{\mathrm{route}}\) |
| `O_G` as `O_G` with underscore | \(O_G\) with true subscript G |
| Formula as one long ASCII string | Multi-line, spaced operators, italic vars |

Implementation:
- **SVG**: `R<tspan baseline-shift="sub" font-size="…">task</tspan>`
- **PPTX**: run with `a:rPr/@baseline="-25000"` (subscript). Provide a
  `txt_math(segments)` helper: list of `(text, is_subscript)`.

**Keep underscores only for code tokens**: `go_high`, `go_low`, JSON keys
like `fake_score`. Never for reward/loss/feature symbols.

Formula box must fully contain every line with padding; wrap between terms
(`+ γ…` on next line), not mid-subscript.

---

## Layout integrity (mandatory)

Hard QA before delivery:

- [ ] **No overlap** — text never intersects chips, images, or other boxes
- [ ] **No overflow** — every label inside its parent with ≥6–8px padding
- [ ] **No truncation** — subtitles like “frozen · external experts” fully visible
- [ ] Chip placement: **text block first (full width), chip in reserved slot**
  (card bottom or separate column with its own width budget)
- [ ] Never drop a chip on top of a label (classic failure: chip over “T3 ELA”)
- [ ] Trajectory cards tall enough that final lines (`→ adopt`) stay inside
- [ ] Visually inspect densest panels at **100% zoom** after export

If both text and image are needed in one card:

```
┌─ card ─────────────┐
│ Title               │
│ 1 / 2 / 3 lines     │  ← text-only band
│ → outcome           │
│      [ chip ]       │  ← reserved bottom/side slot
└─────────────────────┘
```

---

## Asset / chip generation

Generate chips when missing — **only** flowchart-ready, accurate assets:

| Allowed | Forbidden |
|---------|-----------|
| Input scene crop matching domain | Decorative posters / unrelated art |
| Grad-CAM-like attention | Text/watermarks/UI chrome inside image |
| ELA / high-pass / noise residual | Vague “AI slop” textures that don’t match role |
| Small square/rect, thin border | Oversized hero photos as the whole figure |

Workflow: generate → **visual QA** → center-crop → resize → `figures/chips/` →
embed (SVG data-URI or PPTX `add_picture`). Reject and regenerate on fail.

Do **not** invent fake metrics or dataset screenshots that claim to be real
results.

---

## Composition templates

Choose from Method + user refs — **no default paper layout**. Not every
figure should look like an agent loop + trajectory strip.

- **Type A — Agent / multi-stage**: inference loop + tools + optional
  trajectories; training panels if the Method has SFT/RL.
- **Type B — Network rail**: L→R encoders → fusion → heads; optional right
  inset for the novel block.
- **Type C — Prompt / contrastive**: dual streams, frozen/trainable badges,
  cosine / loss marks.
- **Hybrid / custom**: follow the user's Method narrative and any reference
  figure they prefer.

If unsure, ask which composition matches the paper — do not force Type A.

---

## Deliverables

In order of preference:

1. **Editable native-shape `.pptx`** — selectable text boxes & shapes
2. **Vector `.svg`** — print/vector master
3. **High-res `.png`** — preview / paper insert

Rules:
- Never ship a PPTX whose only content is one flattened screenshot.
- Prefer programmatic native shapes (python-pptx) + optional Computer Use
  polish in PowerPoint when available.
- Version before overwriting an open deck (`*_editable.pptx` if lock exists).
- Delivery note: one paper-style caption; assumptions; which refs were used;
  whether PPT GUI edit was done.

Suggested paths:
`figures/<name>.svg`, `.png`, `_editable.pptx`, `figures/chips/`,
`figures/refs_real/`.

---

## Anti-patterns (do not ship)

- Equal-weight empty card walls
- 7–8pt dense paragraphs; unreadably small type
- Text overlapping chips or spilling outside rounded cards
- ASCII math `R_task` / `L_cls` instead of true subscripts
- Rainbow arrows, neon, heavy decorative shadows
- AI concept board as the final technical figure
- Wrong/misplaced GitHub demo grammar when user gave real refs
- Invented modules / numbers not in Method
- PPTX = pasted PNG only

---

## Workflow checklist

1. **Collect** Method text + user refs + existing PPT; ignore bad demos.
2. **Truth table** — inputs/outputs, stages, modules (train/freeze), actions,
   losses/rewards, novelty (hero).
3. **Compose** from Method + user refs (Type A/B/C/custom — no forced
   layout); pastel shells; ≤1 hero + optional inset.
4. **Type** with the scale above; shorten copy to keep ≥10pt.
5. **Math** with true subscripts in SVG and PPTX.
6. **Chips** — generate only if needed; QA; place in reserved slots.
7. **Layout QA** — no overlap / no overflow / no truncation at 100% zoom.
8. **Export** SVG + PNG + native PPTX; reopen PPTX to confirm editability.
9. **Deliver** caption + assumptions + ref list + any GUI limitations.

## Implementation hints (Cursor)

- Maintain helpers: `chip()`, `r_sub()` / `math_term()`, `txt_math(segments)`.
- Assert font size ≥10 in PPTX text helpers.
- Forbid `<!-- ... -->` with `--` inside SVG XML comments (breaks Chrome
  rasterize); prefer no XML comments in the SVG string.
- After layout fixes, regenerate **both** SVG/PNG and editable PPTX so they
  stay in sync.
