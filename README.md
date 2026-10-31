# CV paper architecture / framework diagram skill

Reusable agent skill for turning a CV/ML Method section into a
**publication-ready** framework / pipeline figure.

Primary skill: **`paper-framework-diagram`** (quality gates for typography,
layout integrity, true math subscripts, accurate flowchart chips, editable
PPTX). Companion: `cv-paper-architecture-diagram` (PPT / Computer Use
workflow). When both apply, obey `paper-framework-diagram` gates first.

> **Note:** Previous SVG/PNG demos under `examples/` were removed — they were
> not reliable top-venue style references. Always prefer the user’s Method text
> and their own reference figures. Composition follows the paper; do **not**
> force any single layout (e.g. ATAR).

## What it produces

- `architecture-diagram.pptx` — editable PowerPoint master (native shapes)
- `architecture-diagram.pdf` — vector print master (when export is available)
- `architecture-diagram.png` / `.tiff` — high-resolution raster
- optional `architecture-diagram.svg` — vector master
- optional accurate flowchart **chips** (input / heatmap / ELA, etc.)
- one paper-style caption + short assumptions note

Never deliver a PPTX that is only a flattened screenshot.

## Install in Cursor

Copy either or both:

```text
.cursor/skills/paper-framework-diagram/
.cursor/skills/cv-paper-architecture-diagram/
```

into your project (or Cursor user skills). Root `SKILL.md` mirrors
`paper-framework-diagram`.

Computer Use (PowerPoint GUI) and image generation depend on the host; if
unavailable, use SVG/PPTX programmatic fallback and state what was skipped.

## Recommended request

> Use `$paper-framework-diagram` (or `$cv-paper-architecture-diagram`) to turn
> this Method into an editable, publication-ready Fig.1. Follow my reference
> figures for style. Large readable type, no text/image overlap, true math
> subscripts, accurate chips. Export editable PPTX + SVG + PNG.

Include venue, paper width, language, and whether an existing PPT must be
preserved.

## Hard quality gates (summary)

See `SKILL.md` and `references/reference-qa.md` for the full checklist.

- Type hierarchy with **≥10pt** hard floor on ~1400px canvas
- **No** text overlapping chips; **no** text overflowing boxes
- Math as true subscripts (`R_task` ASCII banned for symbols)
- Chips must be flowchart-ready and visually QA’d
- Composition from Method + user refs — no forced template
- Pre-delivery QA checklist in `references/reference-qa.md`

## Repo layout

```text
SKILL.md                                      # paper-framework-diagram (primary)
.cursor/skills/paper-framework-diagram/       # Cursor install path
.cursor/skills/cv-paper-architecture-diagram/ # PPT / CUA workflow
references/ppt-computer-use.md
references/reference-qa.md
agents/openai.yaml
```
