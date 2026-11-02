---
name: cv-paper-architecture-diagram
description: >-
  Create or refine publication-ready computer-science paper framework,
  system, pipeline, algorithm, and method diagrams. Use with a paper Method,
  system description, algorithm, reference figure, or existing PPT across
  systems, software engineering, algorithms, databases, networking, security,
  distributed computing, HCI, and AI/ML/CV. Produce an editable PowerPoint
  figure with optional visual directions and PDF/PNG/TIFF exports. Do not use
  for decorative infographics or generic slide styling without a paper method.
---

# Computer-science paper architecture diagram

**Quality gates:** when `paper-framework-diagram` is installed, use it with
this skill. Its quality gates take precedence for typography, layout integrity,
true math subscripts, accurate chips, and editable PPTX. This skill also
contains enough guidance to run by itself. Do **not** force any single paper
layout (e.g. ATAR). Do **not** treat repository demos as style truth — use the
user Method and their reference figures.

## Host portability

Use the host's available filesystem, image, PDF, PowerPoint, and computer-use
tools. Tool names and GUI integrations differ across Claude Code, Codex, and
Cursor, so never hard-code a host-specific tool call. If a GUI or image
generator is unavailable, use a deterministic SVG/PDF/PPTX path when possible
and report which deliverables could not be produced. Resolve all links in this
skill relative to its own `references/` directory.

The legacy skill name remains `cv-paper-architecture-diagram` for compatibility,
but the scope covers computer-science research broadly, not only computer
vision. Turn a paper method into a technically faithful, publication-ready figure. The
default deliverable is an editable `.pptx` plus a vector `.pdf` and a
high-resolution raster export. Use the existing SVG generator only as a
fallback or as a way to prototype a difficult composition; do not flatten the
final figure into one screenshot when a native PowerPoint edit is possible.

## Operating contract

- Treat the user's Method text, equations, code, and reference figures as the
  source of truth. Do not invent modules, losses, datasets, or results.
- Preserve the semantics of an existing `.pptx` while improving hierarchy,
  spacing, typography, connectors, and visual polish. Save a versioned copy
  before editing an existing deck.
- Prefer PowerPoint through the host's computer-use integration when it is
  available. Do not assume any host has GUI automation or image generation
  configured. Use Keynote or LibreOffice only as a stated fallback. If no GUI
  application is available, produce the best editable SVG/PDF approximation
  and clearly report that no PPT GUI edit was performed.
- Keep labels editable. Use generated images only for visual direction and
  concrete raster chips such as a photo crop, heatmap, mask, or distribution
  inset; never rely on generated raster text for technical labels.
- Keep all technical symbols, tensor shapes, trainable/frozen states, and loss
  names faithful to the source. Ask one focused question only when a missing
  fact blocks a correct figure; otherwise choose a sensible default and state
  it in the delivery note.

## End-to-end workflow

### 1. Inspect the request and source material

Collect the Method text or paper PDF, reference images, existing PPT, target
venue, intended paper width, language, and requested outputs. If no size is
given, use a landscape slide with a paper-safe aspect ratio and keep a generous
outer margin. Build a short content truth table before drawing:

| Item | Required content |
|---|---|
| Inputs/outputs | Data, requests, events, queries, states, messages, tensors, predictions |
| Stages | Preprocessing, execution, training, deployment, evaluation, or other phases |
| Components | Exact modules, services, algorithms, actors, and state ownership |
| Operators | Transformations, control flow, synchronization, communication, or mathematical operations |
| Objectives | Exact losses, cost functions, invariants, metrics, or decision criteria |
| Novelty | One hero block and the detail that deserves an inset |

Choose a composition that fits the research contribution. Examples include:

- **System overview:** services, actors, data stores, trust boundaries, and
  control/data paths.
- **Algorithm or theory:** inputs, ordered operations, branch/loop conditions,
  invariants, and outputs; keep equations tied to the source.
- **Data or query pipeline:** stages, transformations, intermediate forms,
  indexes, schedulers, and measured outputs.
- **Learning or inference method:** encoders, prompts, trainable/frozen
  components, objectives, tools, and evaluation, when present in the paper.
- **Interaction or protocol:** users/agents/peers, messages, states, timing,
  and feedback paths.

### 2. Generate a visual direction before building the figure

When the user wants exploration or the composition is unclear and an image
generation tool is available, use it to make two or three **horizontal concept
boards**. Prompt them as `infographic-diagram` or `scientific-educational`
references and vary composition, density, and palette. Ask for no tiny labels,
no fake equations, no watermark, and no final technical claims.

The concept boards answer “what should the visual rhythm feel like?” They are
not the final figure. Select one direction, record its palette/spacing/hero
module, then rebuild the diagram with editable shapes and text in PPT. If the
user already supplied a strong reference or explicitly wants direct editing,
skip this stage and proceed to the figure specification. If image generation
is unavailable, continue from the Method and references; state that no AI
concept image was generated.

### 3. Write the figure specification

Before touching the GUI, decide:

- canvas ratio and target physical width;
- panel hierarchy and reading order;
- exact module labels, symbols, and tensor shapes;
- arrow routes and crossing policy;
- one visual treatment for the novel module and its inset;
- font family, sizes, line weights, corner radii, and color roles;
- which raster chips need to be generated or extracted;
- export names and target pixel dimensions.

Use a single left-to-right data flow per rail. Separate training stages into
stacked panels. Make the novel contribution visually dominant once, then
explain it in a dashed zoom inset rather than repeating the same decoration.

### 4. Build the editable figure in PowerPoint with Computer Use

Use the host's computer-use integration when available. Start by inspecting the
current desktop state, select the presentation app, open the user's `.pptx` or
create a new deck, and confirm the canvas before placing objects. A detailed
interaction checklist is in [references/ppt-computer-use.md](references/ppt-computer-use.md).

Build with native editable objects:

- text boxes for every label, equation, caption, and legend;
- rectangles, rounded rectangles, lines, arrows, and connectors for structure;
- groups for repeated cards, tensor cuboids, and inset assemblies;
- imported raster images only for approved content chips;
- alignment, distribution, guides, and consistent z-order for every rail.

Set the slide size before layout. Use a custom size derived from the intended
paper width when known; otherwise use a landscape working canvas and preserve
safe margins. Keep the final figure on one slide unless the user explicitly
requests a multi-slide explainer.

Take a screenshot after each meaningful build pass. At minimum, inspect the
whole slide, the densest panel, and the smallest labels at 100% zoom. Fix
overlaps, clipped text, ambiguous arrow direction, weak contrast, and uneven
spacing before exporting.

### 5. Export and verify

Save the editable source first, then export:

- `architecture-diagram.pptx` as the editable master;
- `architecture-diagram.pdf` as the vector print master;
- `architecture-diagram.png` or `.tiff` at the requested final width and
  preferably 300–600 dpi;
- optional `.svg` when the app or SVG fallback supports it;
- `concept-direction-01.png` and selected concept references when the user
  requested the exploration stage.

Prefer rasterizing the PDF at the target dpi when PowerPoint's direct image
export is limited. Verify the exported file by reopening it or rendering a
preview, checking the pixel dimensions, and confirming that text and arrows
remain legible. Never claim a file was exported or edited if the tool did not
return evidence of that action.

## Figure grammar

Use these motifs when they match the Method. They are a visual vocabulary, not
permission to add unsupported components.

- **Concrete chips:** real input crops, attention/similarity heatmaps, masks,
  JSON or short text bubbles, and distribution contours.
- **Named math:** `epsilon_V`, `epsilon_mm`, `L_*`, `X_cls`, `phi^g`,
  `MatMul -> Scale -> Softmax`, cosine `C`, and margins when present in the
  source.
- **Region cards:** cream, blue, lavender, mint, and soft-gray shells with
  dashed sub-boxes for nested stages.
- **Tensor/token language:** cuboids, patch/class tokens, prompt slots `1...L`,
  and explicit tensor dimensions when useful.
- **State badges:** use a consistent text or color badge for trainable,
  frozen, and LoRA/adapters. Put the legend once, near the top-right.
- **Dual streams:** keep image and text encoders separate until their actual
  fusion point.
- **Hero inset:** one peach/pink novel block with a dashed leader to a larger
  QKV, prompt, attention, or loss-detail inset.

### Venue-style visual system

| Role | Fill | Stroke |
|---|---|---|
| Vision / processing | `#D6E6F5` | `#5B7A9D` |
| Text / language | `#D9E8F8` | `#5B7A9D` |
| Novel block / head | `#F7D6C8` or `#F5C6C8` | `#C48B6A` or `#C47A8A` |
| Real / positive bank | `#D8F0D8` | `#5A9A5A` |
| Region shell | `#FFF6E0`, `#EAF2FB`, `#F0EAF8`, `#E7F2E9` | muted matching stroke |
| Canvas | `#FFFFFF` | none |

Use Helvetica, Arial, Aptos, or another available sans-serif. Use a restrained
title, readable body labels, italic math, consistent line weights, and gutters
of at least 8 px at the working scale. Use color-blind-safe contrast and do
not encode a critical distinction by color alone.

## Hard quality gates

- The figure reads at a glance and still survives two-column paper scale.
- Every arrow has one clear direction and lands on the intended object.
- No text is clipped, microscopic, rasterized unnecessarily, or hidden behind
  a shape.
- The figure contains at least one concrete visual chip when the Method allows
  one; it is not a grid of empty boxes.
- The novel block has one clear visual emphasis and an explanatory inset when
  the Method contains a non-trivial mechanism.
- Losses, symbols, modules, and trainable/frozen states match the source.
- The palette is restrained: no neon, rainbow arrows, decorative 3D, or heavy
  shadows. Keep the background clean and the hierarchy intentional.
- The editable `.pptx` remains usable: native text and shapes are selectable,
  grouped sensibly, and aligned to a stable canvas.
- Exported PDF and raster files have been visually inspected and their output
  dimensions are known.

## Anti-patterns

Avoid equal-weight empty rectangles, a one-shot diffusion image as the final
diagram, generated text inside technical figures, arbitrary icons, invented
modules, crossing arrows that cannot be traced, peach applied everywhere,
rainbow color coding, tiny labels, and a flattened screenshot presented as an
editable source.

## Delivery note

Report the files actually created, the selected visual direction, the target
canvas/export dimensions, and any assumptions or limitations. Include one
paper-style caption line. If the GUI fallback was used, say which application
was used and which edit/export steps could not be performed.
