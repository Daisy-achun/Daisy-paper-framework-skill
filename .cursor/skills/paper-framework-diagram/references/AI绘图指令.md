# AI 绘图指令（用户 docx 真源 · 导入）

> 源文件：`AI绘图指令.docx`（2026-10）。画**网络/方法管线**时以本文件色板与布局为硬约束；勿擅自改成奶油 Agent 壳，除非用户指定 `agent-panel`。

You are an expert scientific illustrator. Create a high-quality, publication-ready
Network Architecture / Method Diagram based on the technical description provided.

## Visual Style & Aesthetic (Strictly Follow)

**Style:** Flat 2D vector art — clean, professional, academic.  
**No** 3D drop shadows, **no** photorealism, **no** purple neon / dark theme.

**Color Palette — soft Morandi pastel:**

| Role | Hex | Use |
|------|-----|-----|
| Processing blocks | `#D0E0F0` | Light Periwinkle Blue |
| Attention / special ops | `#FAD7C5` | Soft Peach / Salmon |
| Data flows / backbone | Pale Mint `#E8F5E9` or Light Gray `#F5F5F5` | rails, tensors |
| Canvas | `#FFFFFF` | white only |

**Layout:**

- **Main Pipeline:** Horizontal L→R (`Input → Backbone → Head` / Method stages).
- **Detail Blocks:** Exploded / zoom-out boxes connected by **dashed** leaders for
  complex modules (Attention, Tool internals, loss heads).
- Align to a **strict grid**; Manhattan arrows (thin black, straight or 90°).

**Elements:**

- Tensors as flattened rectangles (or light isometric cubes only if Method is CNN).
- Math ops in circles: `+` / `×`.
- High contrast text placeholders; organized, not cluttered.
- Optional small Legend.

**Technical content:** paste the full Method where indicated by the caller.

## Composition Requirements

- Text placement logical even before final copy.
- Not cluttered; blocks grid-aligned.
- Include legend area style if Method needs 🔥/❄ or route colors.
