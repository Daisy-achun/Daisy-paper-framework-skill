#!/usr/bin/env python3
"""Build editable native-shape PPTX matching the SVG framework figure.

Coordinate system: SVG 1280×640 → slide 13.333" × 6.667" (scale = 13.333/1280).
No embedded PNG. All labels are editable text boxes.
"""
from __future__ import annotations

from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "figures"

# SVG → inches
SX = 13.333 / 1280.0
SY = 6.667 / 640.0


def x(v: float) -> int:
    return int(v * SX * 914400)


def y(v: float) -> int:
    return int(v * SY * 914400)


def w(v: float) -> int:
    return int(v * SX * 914400)


def h(v: float) -> int:
    return int(v * SY * 914400)


def rgb(hex6: str) -> RGBColor:
    hex6 = hex6.lstrip("#")
    return RGBColor(int(hex6[0:2], 16), int(hex6[2:4], 16), int(hex6[4:6], 16))


C = {
    "cream": "#FFF8EC",
    "cream_s": "#E0D2B8",
    "blue": "#D6E6F5",
    "blue_s": "#5B7A9D",
    "blue_card": "#EAF2FB",
    "blue_card_s": "#B0C4D8",
    "peach": "#F7D6C8",
    "peach_s": "#C48B6A",
    "coral": "#FAD7C5",
    "coral_s": "#C48B6A",
    "coral2": "#F5C6C8",
    "coral2_s": "#C47A8A",
    "mint": "#E7F2E9",
    "mint_s": "#A8C4B0",
    "mint_f": "#D8F0D8",
    "mint_fs": "#5A9A5A",
    "lav": "#F0EAF8",
    "lav_s": "#D0C4E0",
    "white": "#FFFFFF",
    "text": "#222222",
    "muted": "#555555",
    "dim": "#666666",
    "arrow": "#4A6FA5",
    "dash": "#9AA4B0",
    "chip": "#C8D4B8",
    "chip_s": "#7A8A6A",
}


def rect(slide, xv, yv, wv, hv, fill, stroke, sw=1.15, round_=True, dash=False):
    sh = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE if round_ else MSO_SHAPE.RECTANGLE,
        x(xv), y(yv), w(wv), h(hv),
    )
    sh.fill.solid()
    sh.fill.fore_color.rgb = rgb(fill)
    sh.line.color.rgb = rgb(stroke)
    sh.line.width = Pt(sw)
    if round_:
        try:
            sh.adjustments[0] = 0.08
        except Exception:
            pass
    if dash:
        # prstDash via OOXML
        spPr = sh._element.spPr
        ln = spPr.find(qn("a:ln"))
        if ln is None:
            ln = etree.SubElement(spPr, qn("a:ln"))
        for old in list(ln.findall(qn("a:prstDash"))):
            ln.remove(old)
        d = etree.SubElement(ln, qn("a:prstDash"))
        d.set("val", "dash")
    return sh


def tb(slide, xv, yv, wv, hv, lines, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE):
    box = slide.shapes.add_textbox(x(xv), y(yv), w(wv), h(hv))
    tf = box.text_frame
    tf.word_wrap = True
    try:
        tf._txBody.bodyPr.set("anchor", {MSO_ANCHOR.TOP: "t", MSO_ANCHOR.MIDDLE: "ctr", MSO_ANCHOR.BOTTOM: "b"}[valign])
    except Exception:
        pass
    first = True
    for item in lines:
        if isinstance(item, str):
            item = (item, 10, False, False, "text")
        text, size, bold, italic, color_key = item
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.alignment = align
        p.space_before = Pt(0)
        p.space_after = Pt(0)
        run = p.add_run()
        run.text = text
        run.font.name = "Helvetica"
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.italic = italic
        run.font.color.rgb = rgb(C.get(color_key, color_key) if color_key.startswith("#") else C[color_key])
    return box


def arrow(slide, x1, y1, x2, y2, dashed=False):
    conn = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, x(x1), y(y1), x(x2), y(y2))
    conn.line.color.rgb = rgb(C["arrow"])
    conn.line.width = Pt(1.15)
    ln = conn.line._ln
    for child in list(ln):
        if child.tag.endswith("tailEnd") or child.tag.endswith("headEnd"):
            ln.remove(child)
    tail = etree.SubElement(ln, "{http://schemas.openxmlformats.org/drawingml/2006/main}tailEnd")
    tail.set("type", "triangle")
    tail.set("w", "med")
    tail.set("len", "med")
    if dashed:
        d = etree.SubElement(ln, "{http://schemas.openxmlformats.org/drawingml/2006/main}prstDash")
        d.set("val", "dash")
    return conn


def hm_block(slide, xv, yv, n=5, m=3, cell=7, seed=0):
    cols = [
        "#F8E8E0", "#F0D0C8", "#E8A090", "#E07060", "#E8D8D0",
        "#F0D0C8", "#E07060", "#F0C8C0", "#E8D0C8", "#E0D0C8",
        "#E8C0B0", "#E8A090", "#E07060", "#F0C8C0", "#E0D0C8",
    ]
    for j in range(m):
        for i in range(n):
            c = cols[(j * n + i + seed) % len(cols)]
            r = slide.shapes.add_shape(
                MSO_SHAPE.RECTANGLE,
                x(xv + i * cell), y(yv + j * cell), w(cell), h(cell),
            )
            r.fill.solid()
            r.fill.fore_color.rgb = rgb(c)
            r.line.color.rgb = rgb("#CCCCCC")
            r.line.width = Pt(0.4)


def build():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(6.667)
    slide = prs.slides.add_slide(prs.slide_layouts[6])

    # Title + legend
    tb(slide, 22, 8, 900, 22, [("Fig. 1. Band-Routing Tool-Aware Forensics Agent (v2.0).", 13, True, False, "text")], align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP)
    tb(slide, 980, 6, 280, 22, [("🔥 Trainable   ❄ Frozen   ⚙ LoRA", 10, False, False, "muted")], align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP)

    # (a) shell
    rect(slide, 18, 38, 820, 360, C["cream"], C["cream_s"], sw=1.2)
    tb(slide, 34, 42, 780, 22, [("(a) Inference: available candidates → band route → tools → fuse/reject", 11, True, False, "text")], align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP)

    # Input chip
    rect(slide, 36, 78, 86, 62, C["chip"], C["chip_s"], sw=1.0, round_=False)
    rect(slide, 44, 112, 14, 22, "#2A4A8A", "#2A4A8A", sw=0.5, round_=False)
    rect(slide, 64, 110, 12, 24, "#C8C8C8", "#999999", sw=0.5, round_=False)
    rect(slide, 84, 108, 12, 26, "#333333", "#222222", sw=0.5, round_=False)
    oval = slide.shapes.add_shape(MSO_SHAPE.OVAL, x(98), y(92), w(12), h(12))
    oval.fill.solid(); oval.fill.fore_color.rgb = rgb("#F0E090"); oval.line.fill.background()
    rect(slide, 90, 114, 20, 16, C["coral2"], C["coral2_s"], sw=1.0, round_=False)
    tb(slide, 36, 144, 86, 16, [("Input image x", 8, False, False, "muted")])

    rect(slide, 36, 170, 86, 32, C["blue"], C["blue_s"], sw=1.0)
    tb(slide, 36, 170, 86, 32, [("G(x)", 10, True, True, "text"), ("semantic prior", 7.5, False, False, "muted")])
    rect(slide, 36, 208, 86, 32, C["blue"], C["blue_s"], sw=1.0)
    tb(slide, 36, 208, 86, 32, [("D(x)", 10, True, True, "text"), ("anomaly map", 7.5, False, False, "muted")])
    tb(slide, 36, 244, 86, 16, [("scene / attn", 8, False, False, "dim")])

    arrow(slide, 122, 109, 150, 118)
    arrow(slide, 122, 186, 150, 145, dashed=True)
    arrow(slide, 122, 224, 150, 210, dashed=True)

    # Band candidates (dashed shell)
    rect(slide, 150, 74, 150, 200, C["white"], C["dash"], sw=1.15, dash=True)
    # make fill none-ish: white is ok for PPT
    tb(slide, 150, 76, 150, 30, [("Band candidates", 10, True, False, "text"), ("(not forced)", 8, False, True, "dim")])

    rect(slide, 162, 116, 126, 68, C["blue"], C["blue_s"], sw=1.0)
    tb(slide, 162, 118, 126, 16, [("High Top-K", 10, True, False, "text")])
    hm_block(slide, 178, 138, 5, 3, 7, 0)
    tb(slide, 162, 166, 126, 14, [("high-semantic", 7.5, False, False, "muted")])

    rect(slide, 162, 194, 126, 68, C["blue"], C["blue_s"], sw=1.0)
    tb(slide, 162, 196, 126, 16, [("Low Top-K", 10, True, False, "text")])
    hm_block(slide, 178, 216, 5, 3, 7, 3)
    tb(slide, 162, 244, 126, 14, [("low / expert", 7.5, False, False, "muted")])

    arrow(slide, 300, 150, 328, 160)
    arrow(slide, 300, 228, 328, 210)

    # Policy Agent hero
    rect(slide, 328, 74, 178, 200, C["peach"], C["peach_s"], sw=1.7)
    tb(slide, 328, 78, 178, 32, [("Policy Agent ★", 11, True, False, "text"), ("Qwen2.5-VL  ⚙ LoRA", 9, False, False, "muted")])
    rect(slide, 348, 118, 40, 28, C["blue"], C["blue_s"], sw=1.0)
    tb(slide, 348, 118, 40, 28, [("vis", 8, False, True, "muted")])
    rect(slide, 400, 118, 40, 28, C["coral2"], C["coral2_s"], sw=1.0)
    tb(slide, 400, 118, 40, 28, [("act", 8, False, True, "muted")])
    tb(slide, 450, 120, 40, 24, [("🔥", 12, False, False, "text")])

    rect(slide, 342, 168, 150, 90, C["coral"], C["coral_s"], sw=1.35)
    tb(slide, 342, 170, 150, 16, [("Step A · go_*", 10, True, False, "text")])
    rect(slide, 352, 192, 62, 20, C["white"], C["mint_fs"], sw=1.0)
    tb(slide, 352, 192, 62, 20, [("go_high", 8.5, True, False, "text")])
    rect(slide, 420, 192, 62, 20, C["white"], C["blue_s"], sw=1.0)
    tb(slide, 420, 192, 62, 20, [("go_low", 8.5, True, False, "text")])
    rect(slide, 370, 218, 94, 20, C["white"], C["coral2_s"], sw=1.0)
    tb(slide, 370, 218, 94, 20, [("go_both", 8.5, True, False, "text")])
    tb(slide, 342, 240, 150, 14, [("where is evidence?", 8, False, True, "#6A5A40")])

    # dashed leader note
    tb(slide, 520, 58, 200, 14, [("novel routing inset →", 8.5, False, False, "dim")], align=PP_ALIGN.LEFT)

    arrow(slide, 506, 150, 530, 130)
    arrow(slide, 506, 200, 530, 190)
    arrow(slide, 506, 230, 530, 250)

    # Execute paths
    rect(slide, 530, 74, 168, 200, C["blue_card"], C["blue_card_s"], sw=1.1)
    tb(slide, 530, 76, 168, 18, [("Execute path(s)", 10, True, False, "text")])
    rect(slide, 542, 104, 144, 42, C["blue"], C["blue_s"], sw=1.0)
    tb(slide, 542, 104, 144, 42, [("HIGH", 9.5, True, False, "text"), ("VLM + clues → score_high", 7.5, False, False, "muted")])
    rect(slide, 542, 154, 144, 42, C["mint_f"], C["mint_fs"], sw=1.0)
    tb(slide, 542, 154, 144, 42, [("LOW", 9.5, True, False, "text"), ("Tool Bank → score_low", 7.5, False, False, "muted")])
    rect(slide, 542, 204, 144, 42, C["peach"], C["peach_s"], sw=1.0)
    tb(slide, 542, 204, 144, 42, [("BOTH", 9.5, True, False, "text"), ("then fuse / reject", 7.5, False, False, "muted")])

    # fuse circle
    circ = slide.shapes.add_shape(MSO_SHAPE.OVAL, x(705), y(163), w(22), h(22))
    circ.fill.solid(); circ.fill.fore_color.rgb = rgb(C["white"])
    circ.line.color.rgb = rgb(C["text"]); circ.line.width = Pt(1.15)
    tb(slide, 705, 163, 22, 22, [("⊕", 11, True, False, "text")])

    arrow(slide, 686, 125, 708, 165)
    arrow(slide, 686, 175, 705, 174)
    arrow(slide, 686, 225, 708, 184)

    # Step B
    rect(slide, 736, 74, 88, 200, C["mint"], C["mint_s"], sw=1.1)
    tb(slide, 736, 78, 88, 18, [("Step B", 9.5, True, False, "text")])
    rect(slide, 746, 106, 68, 22, C["mint_f"], C["mint_fs"], sw=1.0)
    tb(slide, 746, 106, 68, 22, [("call_tool", 8, True, False, "text")])
    rect(slide, 746, 134, 68, 22, C["blue"], C["blue_s"], sw=1.0)
    tb(slide, 746, 134, 68, 22, [("fuse", 8, True, False, "text")])
    rect(slide, 746, 162, 68, 22, C["coral2"], C["coral2_s"], sw=1.0)
    tb(slide, 746, 162, 68, 22, [("reject", 8, True, False, "text")])
    tb(slide, 736, 198, 88, 50, [("brake", 7.5, False, False, "muted"), ("not main", 7.5, False, False, "muted"), ("skill", 7.5, False, False, "muted")])

    arrow(slide, 727, 174, 736, 174)

    # Output strip
    rect(slide, 36, 292, 788, 90, C["white"], C["blue_s"], sw=1.1)
    tb(slide, 48, 298, 80, 20, [("Output", 11, True, False, "text")], align=PP_ALIGN.LEFT)
    tb(slide, 120, 298, 200, 20, [("fake_score", 12, True, True, "blue_s"), ("+ path / tool log", 10, False, False, "muted")], align=PP_ALIGN.LEFT)

    rect(slide, 52, 328, 240, 40, C["white"], "#B0B0B0", sw=1.0, dash=True)
    tb(slide, 52, 328, 240, 40, [("JSON path log", 8, True, False, "blue_s"), ('{"route":"go_low","tools":["T1","T3"]}', 7.5, False, False, "muted")], align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.MIDDLE)

    rect(slide, 310, 328, 160, 40, C["mint"], C["mint_fs"], sw=1.0)
    tb(slide, 310, 328, 160, 40, [("GenImage", 9, True, False, "text"), ("prefer go_high", 8, False, False, "#2A7A3A")])
    rect(slide, 486, 328, 160, 40, C["peach"], C["peach_s"], sw=1.0)
    tb(slide, 486, 328, 160, 40, [("Chameleon", 9, True, False, "text"), ("prefer go_low", 8, False, False, "#B05050")])
    rect(slide, 662, 328, 146, 40, C["blue_card"], C["blue_s"], sw=1.0)
    tb(slide, 662, 328, 146, 40, [("v1.0 high-first", 9, True, False, "text"), ("baseline only", 8, False, False, "dim")])

    # Right inset
    rect(slide, 850, 38, 412, 360, C["mint"], C["mint_s"], sw=1.2)
    tb(slide, 850, 44, 412, 36, [("Band-Routing Protocol", 12, True, False, "text"), ("(novel · inset)", 11, True, False, "text")])

    tb(slide, 870, 88, 372, 16, [("1. Action space", 10, True, False, "text")], align=PP_ALIGN.LEFT)
    rect(slide, 870, 108, 372, 70, C["white"], C["mint_s"], sw=1.0)
    tb(slide, 878, 112, 356, 62, [
        ("Step A:  go_high  |  go_low  |  go_both", 9, False, False, "muted"),
        ("Step B:  call_tool(t)∈{T1..T4}  →  fuse | reject", 9, False, False, "muted"),
        ("coarse band first, then fine expert select", 9, False, True, "#6A5A40"),
    ], align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.MIDDLE)

    tb(slide, 870, 190, 372, 16, [("2. Frozen Tool Bank ❄", 10, True, False, "text")], align=PP_ALIGN.LEFT)
    for i, (t, name) in enumerate([("T1", "logistic"), ("T2", "high clues"), ("T3", "ELA / HP"), ("T4", "band re-query")]):
        xx = 870 + i * 94
        ww = 88 if i < 3 else 96
        rect(slide, xx, 210, ww, 48, C["white"], C["mint_fs"], sw=1.0)
        tb(slide, xx, 210, ww, 48, [(t, 10, True, False, "text"), (name, 8, False, False, "muted")])

    tb(slide, 870, 274, 372, 16, [("3. GRPO objective 🔥", 10, True, False, "text")], align=PP_ALIGN.LEFT)
    rect(slide, 870, 294, 372, 84, C["peach"], C["peach_s"], sw=1.2)
    tb(slide, 870, 298, 372, 76, [
        ("R = α R_task + ρ R_route + γ R_select", 11, True, True, "blue_s"),
        ("  + β R_reject − λ R_cost", 11, True, True, "blue_s"),
        ("α ≫ ρ,γ > β,λ · reject = anti-blind-follow brake only", 8.5, False, False, "muted"),
    ])

    # (b) Training
    rect(slide, 18, 414, 1244, 188, C["lav"], C["lav_s"], sw=1.2)
    tb(slide, 34, 420, 1200, 20, [("(b) Training: SFT protocol → GRPO (route + select; reject auxiliary)", 11, True, False, "text")], align=PP_ALIGN.LEFT)

    rect(slide, 36, 452, 300, 132, C["blue"], C["blue_s"], sw=1.1)
    tb(slide, 36, 456, 300, 20, [("Stage 1 · SFT (short)", 11, True, False, "text")])
    rect(slide, 50, 484, 126, 42, C["white"], "#B0B0B0", sw=1.0)
    tb(slide, 50, 484, 126, 42, [("high-prefer →", 8, False, False, "muted"), ("go_high + T2", 8, True, False, "#2A7A3A")], align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.MIDDLE)
    rect(slide, 190, 484, 130, 42, C["white"], "#B0B0B0", sw=1.0)
    tb(slide, 190, 484, 130, 42, [("low-prefer →", 8, False, False, "muted"), ("go_low + T1/T3", 8, True, False, "#B05050")], align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.MIDDLE)
    tb(slide, 36, 534, 300, 40, [
        ("few conflict → reject then re-route", 8.5, False, False, "muted"),
        ("✗ no expert-score cloning", 8.5, True, False, "coral2_s"),
    ])

    arrow(slide, 336, 518, 368, 518)

    rect(slide, 368, 452, 520, 132, C["peach"], C["peach_s"], sw=1.45)
    tb(slide, 368, 456, 520, 32, [("Stage 2 · GRPO  🔥", 11, True, False, "text"), ("group-relative updates on tool-aware trajectories", 9, False, True, "blue_s")])

    # reward bars as shapes
    bars = [(160, C["mint_fs"], "α R_task"), (125, C["blue_s"], "ρ R_route"), (100, "#7A9AB8", "γ R_select"), (45, C["peach_s"], "β R_reject"), (36, "#999999", "−λ cost")]
    for i, (bw, col, lab) in enumerate(bars):
        by = 508 + i * 13
        rect(slide, 392, by, bw, 8, col, col, sw=0.5, round_=False)
        tb(slide, 392 + bw + 6, by - 2, 80, 12, [(lab, 8, False, False, "text")], align=PP_ALIGN.LEFT)

    tb(slide, 640, 508, 220, 70, [
        ("Daily trajectory", 9, True, False, "text"),
        ("go_*  →  call_tool(t)", 9, False, False, "muted"),
        ("→ adopt / fuse", 9, False, False, "muted"),
        ("reject rare (brake)", 9, False, True, "coral2_s"),
    ], align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP)

    rect(slide, 908, 452, 336, 132, C["white"], "#9A8AB0", sw=1.1, dash=True)
    tb(slide, 908, 456, 336, 120, [
        ("Must-pass / baselines", 11, True, False, "text"),
        ("T1 Chameleon: policy > expert_low (0.836)", 9, False, False, "muted"),
        ("T2 GenImage: ≥ high-guided; high go_high", 9, False, False, "muted"),
        ("T3 path rates differ across domains", 9, False, False, "muted"),
        ("v1.0 selective 0.756 = baseline only", 9, False, True, "dim"),
    ], align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP)

    # bottom legend
    legend = [
        (22, C["blue"], C["blue_s"], "Vision / processing"),
        (180, C["coral"], C["coral_s"], "Novel policy / GRPO"),
        (360, C["mint"], C["mint_s"], "Module inset / tools"),
        (540, C["blue_card"], C["blue_card_s"], "Path execution"),
        (700, C["mint_f"], C["mint_fs"], "Frozen Tool Bank"),
    ]
    for lx, fill, stroke, lab in legend:
        rect(slide, lx, 612, 11, 11, fill, stroke, sw=1.0, round_=False)
        tb(slide, lx + 16, 608, 140, 16, [(lab, 9, False, False, "text")], align=PP_ALIGN.LEFT)

    out = OUT / "tool_aware_vlm_grpo_framework.pptx"
    if (OUT / "~$tool_aware_vlm_grpo_framework.pptx").exists():
        out = OUT / "tool_aware_vlm_grpo_framework_editable.pptx"
    prs.save(out)
    print(f"Wrote {out}")
    print(f"Shapes: {len(slide.shapes)}")
    return out


if __name__ == "__main__":
    build()
