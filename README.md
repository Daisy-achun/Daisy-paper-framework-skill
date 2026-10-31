# CV paper architecture diagram

Reusable skill for **publication-ready** CV/ML paper figures (CVPR / ICCV / NeurIPS style).

## Install

- Cursor: copy `.cursor/skills/cv-paper-architecture-diagram/` into a project
- Or use [SKILL.md](./SKILL.md) with Grok Bot / Cursor skills

## Examples

| File | Description |
|------|-------------|
| [examples/figure-two-stage-v3.png](./examples/figure-two-stage-v3.png) | Two-stage detection + LLM explanation demo |
| [examples/figure-architecture-v2.png](./examples/figure-architecture-v2.png) | Type-B alignment / MGCA-style pipeline |
| [examples/generate_two_stage_figure.py](./examples/generate_two_stage_figure.py) | Python script that writes the SVG (and PNG via `cairosvg`) |

```bash
cd examples
python3 generate_two_stage_figure.py   # needs: pip install cairosvg
```

Figures are **programmatic SVG** (rects/text/arrows in Python), not diffusion one-shots.
