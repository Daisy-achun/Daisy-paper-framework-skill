---
name: paper-framework-diagram
description: >-
  Draw publication-ready computer-science paper framework, pipeline, system,
  and method figures (论文流程图 / Fig.1 / method diagram). Use for any request to draw,
  redraw, polish, or export such figures. Enforces top-venue visual grammar
  from real top-venue refs: large readable type, no text/image overlap, true
  math subscripts, accurate flowchart chips, editable PPTX — not low-quality
  demos or flattened screenshots. Composition follows the Method and the
  user's refs; do not force any single paper's layout (e.g. ATAR). Do not use
  for decorative infographics or generic slide styling without a paper method.
---

# Computer-science paper framework / pipeline diagram

## When to use

Trigger on: computer-science paper figure, 论文流程图, pipeline/architecture/
framework/system/method figure, Fig.1, algorithm flow, system workflow, agent
loop, database query plan, compiler pipeline, network protocol, security
pipeline, distributed workflow, HCI interaction flow, ML/CV training figure,
or polish of an existing paper figure/PPTX. Apply across computer science,
including systems, software engineering, algorithms and theory, databases,
networking, security, distributed computing, HCI, and AI/ML/CV.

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

## Host portability

This is an instruction-only Agent Skill. It must work when loaded by Claude
Code, Codex, or Cursor from any supported skill directory. Use the host's
available filesystem, image, PDF, PowerPoint, and computer-use tools; do not
assume a tool name, GUI application, shell, or image-generation integration.
If a requested capability is unavailable, continue with the best deterministic
fallback and state the limitation in the delivery note. Never claim that a
PPTX, PDF, or raster export was created without checking the file on disk.

The `references/` directory is part of this skill. Resolve links relative to
the directory containing this `SKILL.md`; do not depend on the repository root
or on another skill being installed. The companion skill may be used together
with this one, but this file remains complete on its own.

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
3. **Semantic color roles** — assign restrained colors to the paper's actual
   stages, actors, trust boundaries, or data classes. Example mappings are
   defaults only; do not reuse a palette when its meanings do not fit.
4. **One peach/coral hero** — novel module once, stronger stroke; details in
   inset or dashed leader — not peach everywhere.
5. **Concrete visual evidence** — use a real input crop, intermediate
   representation, query/result sample, protocol message, state snapshot, plot,
   or other domain-appropriate artifact when it clarifies the method. Keep
   labels outside images; do not bake technical text into generated assets.
6. **Consistent color roles** across the whole figure (route vs tool vs
   observe / real vs fake / trainable vs frozen).
7. **Sparse 🔥 / ❄ / ⚙** with a single top-right legend.
8. **Concrete examples when they help** — domain paths, sample I/O, or
   short trajectories only if the Method is agentic / multi-step; skip if
   the figure is a pure network rail or loss diagram.
9. **Stages when present** — show the paper's actual phases (such as
   preprocessing/execution, train/deploy, setup/query/measurement, or protocol
   states) as distinct panels when that improves comprehension. Omit phases
   irrelevant to the contribution.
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

## Domain assets and evidence

Add compact visual evidence when it helps explain the method. Examples include:

| Domain | Useful evidence |
|--------|-----------------|
| CV / ML | Input crops, attention maps, masks, embeddings, or output examples |
| Systems / distributed computing | Nodes, queues, traces, placement, or message snippets |
| Databases / data systems | Query plans, schema fragments, indexes, or result samples |
| Compilers / programming languages | Source-to-IR-to-code stages, AST fragments, or type/state transitions |
| Networking / security | Protocol messages, trust boundaries, packet/state transitions, or threat surfaces |
| HCI / interactive systems | User actions, interface states, feedback, or study task flow |
| Algorithms / theory | Compact pseudocode structure, recurrence, invariant, or proof dependency |

Use evidence from the paper or clearly marked illustrative examples. Never
invent empirical results or present synthetic evidence as measured data.
Generated assets may not contain technical text, watermarks, UI chrome, or
decorative material unrelated to the method.

Do **not** invent fake metrics or dataset screenshots that claim to be real
results.

---

## Composition templates

Choose from the paper's method and user references — **no default paper layout**.

- **System / service architecture**: components, data stores, boundaries,
  interactions, and control/data flow.
- **Algorithm / theory**: ordered steps, branches, loops, invariants, and proof
  or dependency structure.
- **Data / query pipeline**: inputs, transformations, intermediate forms,
  execution strategy, and outputs.
- **Protocol / interaction flow**: actors, messages, states, timing, and
  feedback paths.
- **Learning / inference architecture**: encoders, prompts, objectives,
  trainable/frozen states, and evaluation when present.
- **Hybrid / custom**: combine views when required to explain the contribution.

If the paper supports multiple valid views, select the one that best explains
the main contribution and state the choice. Ask a focused question only when
the missing detail blocks technical correctness.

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
- Drawing before style confirmation when the user did not specify a look
- Smile-face / emoji people as scientific placeholders
- Copying the previous paper’s layout with only labels swapped

---

## Style confirmation (mandatory before drawing)

**Do not jump straight to a final figure.** After reading the Method (and any
paper figures), present **2–4 style options** and wait for the user to pick
one—unless they already named a style or attached a figure as “copy this.”

Each option must differ in **composition and visual language**, not only
palette. Always include at least:

| Option type | When it fits |
|-------------|--------------|
| **Paper-faithful** | Paper already has a Fig.1/Fig.3 — recreate that grammar (icons, stage split, sample cards) |
| **Alternate composition** | Another valid view (rail / dual-stream / protocol / hybrid) that is clearly different |
| **Optional polish path** | Same composition as paper-faithful but denser chips / cleaner type for slide or poster |

State briefly: what differs, which Method parts are emphasized, and which refs
drive the look. **Only after the user chooses** build assets and export.

Never reuse the last project’s layout (e.g. agent-loop + Tool Bank + twin
SFT/GRPO cards) just because it is familiar.

---

## Icon & chip generation spec

Placeholders must look like **publication figure assets**, not toy drawings.

### Forbidden
- Stick smile faces / emoji-head “people” as model or data stand-ins
- Flat yellow emoji as human evaluation
- Random stock clutter, watermarks, UI chrome, baked-in technical labels
- Reusing the same peach pastel card wall across unrelated papers

### Preferred evidence chips
- **Real crops** from the paper PDF / user assets when available
- Else **generated** domain chips: face/scene crops, attention/ELA maps,
  draft/verify grids, document snippets — photoreal or clean scientific
  illustration; labels stay **outside** the image

### Icons (process / actor glyphs)
When the figure needs icons (model, human annotation, reward, tools):

1. Style target: clean **2D product illustration** — soft gradient, light
   shadow, readable at 48–96 px (see user `icon_examples` boards when
   provided).
2. One concept per icon; consistent stroke weight and corner radius across
   the set.
3. Palette roles: tech/logic = blue; human/annotation = warm orange/coral;
   success/accept = green; reject/error = red; novel module = one stronger
   accent.
4. Naming: `NN_role_snake_case.png` (e.g. `01_base_model.png`,
   `05_human_annotation.png`).
5. Generate a small **icon sheet**, visual-QA, reject ugly/off-brief icons,
   then embed.
6. Prefer SVG/PNG icons with transparent or white ground; no tiny illegible
   text inside the glyph.

If generation quality is poor, fall back to **paper crops + typography**
rather than shipping smile faces.

---

## Workflow checklist

1. **Collect** Method text + paper figures + user refs; ignore bad demos.
2. **Truth table** — inputs/outputs, stages, components, actors, operations,
   states, objectives/metrics, and the novel contribution.
3. **Style options** — present 2–4 options (paper-faithful + alternatives);
   **wait for user choice** unless already specified.
4. **Compose** from Method + chosen style (system/algorithm/pipeline/protocol/
   learning/custom — no forced layout); semantic colors; ≤1 hero + optional
   inset.
5. **Type** with the scale above; shorten copy to keep ≥10pt.
6. **Math** with true subscripts in SVG and PPTX.
7. **Assets** — paper crops and/or generated chips/icons per the spec; QA;
   reserved slots only.
8. **Layout QA** — no overlap / no overflow / no truncation at 100% zoom.
9. **Export** SVG + PNG + native PPTX; reopen PPTX to confirm editability.
10. **Deliver** caption + assumptions + ref list + chosen style + GUI limits.

## Implementation hints (Cursor)

- Maintain helpers: `chip()`, `r_sub()` / `math_term()`, `txt_math(segments)`.
- Assert font size ≥10 in PPTX text helpers.
- Forbid `<!-- ... -->` with `--` inside SVG XML comments (breaks Chrome
  rasterize); prefer no XML comments in the SVG string.
- After layout fixes, regenerate **both** SVG/PNG and editable PPTX so they
  stay in sync.
