# CV paper architecture diagram

Reusable skill for turning a computer-vision or machine-learning Method
section into a technically faithful, publication-ready framework diagram.
It can explore visual directions with AI image generation, then use available
computer-use tools to build the final figure from editable PowerPoint shapes
and text.

## What it produces

When the required tools are available, the skill aims to deliver:

- `architecture-diagram.pptx` — editable PowerPoint master
- `architecture-diagram.pdf` — vector print master
- `architecture-diagram.png` or `.tiff` — high-resolution raster export
- optional `architecture-diagram.svg`
- optional `concept-direction-01.png` / `concept-direction-02.png` — visual
  direction references, never the technical final figure
- one paper-style caption line and a short assumptions/limitations note

If PowerPoint is unavailable, it uses Keynote/LibreOffice when possible. With
no presentation GUI, the existing SVG generator remains the deterministic
fallback and the skill reports that no editable PPTX was created.

AI concept generation and GUI automation depend on tools configured in the
agent host; the skill does not imply that those tools are available
automatically.

## Install in Cursor

Copy `.cursor/skills/cv-paper-architecture-diagram/` into the same path in
your project, or install it in Cursor's user skills directory for
cross-project use. Cursor can load the `SKILL.md` instructions, but opening
and editing desktop PowerPoint requires a computer-use MCP server or
equivalent GUI automation tool configured in Cursor. AI concept boards also
require an image-generation tool. Without those integrations, the skill can
still specify the figure and use the SVG fallback; it must state which
deliverables it could not create.

## Recommended request

Send the skill to Codex or Cursor together with the paper Method text or PDF, any
reference figures, and an existing `.pptx` if one exists. A useful request is:

> Use `$cv-paper-architecture-diagram` to turn this Method section into a
> CVPR-style framework figure. First propose two visual directions, then open
> the supplied PPT in PowerPoint with Computer Use, rebuild the selected
> direction with editable shapes and text, and export an editable PPTX, vector
> PDF, and 600-dpi PNG.

Include the target venue, paper width or aspect ratio, preferred language, and
whether the source deck must be preserved in place. If omitted, the skill
chooses a landscape paper-safe canvas and states the assumption.

## Existing SVG demo

The repository still contains programmatic examples for users who need a
deterministic vector fallback:

```bash
cd examples
python3 generate_two_stage_figure.py
```

The script writes `figure-two-stage-v3.svg` and, when `cairosvg` is installed,
an accompanying PNG. These examples are references for diagram grammar; they
are not a substitute for the editable PPT workflow.
