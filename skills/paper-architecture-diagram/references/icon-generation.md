# Icon & chip generation (paper figures)

Use with `paper-framework-diagram`. Goal: assets that survive zoom on a
conference Fig.1 — not emoji placeholders.

## Before generating

1. Prefer crops from the **paper PDF** or user-supplied boards.
2. If generating, write a one-line brief per asset: role, colors, forbidden
   elements.
3. Keep a consistent set: same perspective (slight 3/4 or flat 2D), soft
   shadow, no competing styles in one figure.

## Icon brief template

```text
Role: <base model | human annotation | reward | tool | dataset>
Style: clean 2D product illustration, soft gradient, light shadow
Size: 512×512 master → downscale to 64–96 px in figure
Palette: <blue tech | coral human | green accept | red reject>
Must show: <1–2 concrete objects>
Must NOT: smile-face stickers, emoji heads, tiny unreadable text, watermark
Filename: NN_role_snake_case.png
```

## QA gate

- Recognizable at ~64 px
- No baked-in equations or paper titles
- Distinct from other icons in the same figure
- Reject and regenerate on failure — do not ship “temporary” smile faces
