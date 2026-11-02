#!/usr/bin/env python3
"""SpotTrace Fig.1 v3 — white bg, no overlap, numbered flowchart steps, tight layout."""
from __future__ import annotations

import base64
import subprocess
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent
OUT = ROOT
CHIPS = ROOT / "chips"
ICONS = ROOT / "icons"
W, H = 1500, 820
SLIDE_W_IN = 13.333
PT_TO_SVG = W / (SLIDE_W_IN * 72)


def svg_pt(pt: float) -> float:
    return round(pt * PT_TO_SVG, 2)


def asset(name: str) -> Path | None:
    for d in (ICONS, CHIPS):
        p = d / name
        if p.exists():
            return p
    return None


def uri(name: str) -> str:
    p = asset(name)
    assert p, name
    return "data:image/png;base64," + base64.b64encode(p.read_bytes()).decode()


def rgb(c: str) -> RGBColor:
    c = c.lstrip("#")
    if len(c) == 3:
        c = "".join(ch * 2 for ch in c)
    return RGBColor(int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16))


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


class Scene:
    def __init__(self):
        self.els: list[dict] = []

    def rect(self, x, y, w, h, fill, stroke, rx=10, dash=False, sw=1.5):
        self.els.append(dict(kind="rect", x=x, y=y, w=w, h=h, fill=fill,
                             stroke=stroke, rx=rx, dash=dash, sw=sw))

    def text(self, x, y, s, size=12, bold=False, italic=False, fill="#222222",
             anchor="start"):
        self.els.append(dict(kind="text", x=x, y=y, content=s, size=size,
                             bold=bold, italic=italic, fill=fill, anchor=anchor))

    def math(self, x, y, segs, size=12, bold=True, italic=True, fill="#222222",
             anchor="start"):
        self.els.append(dict(kind="math", x=x, y=y, segs=segs, size=size,
                             bold=bold, italic=italic, fill=fill, anchor=anchor))

    def image(self, name, x, y, w, h, stroke=None):
        self.els.append(dict(kind="image", name=name, x=x, y=y, w=w, h=h,
                             stroke=stroke))

    def line(self, x1, y1, x2, y2, sw=1.8, color="#546E7A", arrow=True):
        self.els.append(dict(kind="line", x1=x1, y1=y1, x2=x2, y2=y2,
                             sw=sw, color=color, arrow=arrow))

    def step_badge(self, x, y, n, fill="#37474F"):
        self.rect(x, y, 36, 36, fill, fill, rx=18, sw=0)
        self.text(x + 18, y + 24, str(n), size=14, bold=True, fill="#FFFFFF", anchor="middle")


def to_svg(sc: Scene) -> str:
    parts = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        '''  <defs>
    <marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M0 0 L10 5 L0 10 z" fill="#546E7A"/>
    </marker>
    <filter id="sh"><feDropShadow dx="0" dy="1" stdDeviation="1.2" flood-opacity="0.10"/></filter>
    <style>.t{font-family:Helvetica,Arial,sans-serif}.tb{font-weight:700}.tm{font-style:italic}</style>
  </defs>''',
        f'  <rect width="{W}" height="{H}" fill="#FFFFFF"/>',
    ]
    for e in sc.els:
        k = e["kind"]
        if k == "rect":
            dash = ' stroke-dasharray="6 4"' if e["dash"] else ""
            filt = ' filter="url(#sh)"' if e["w"] >= 120 and e["fill"] != "#FFFFFF" else ""
            parts.append(
                f'  <rect x="{e["x"]}" y="{e["y"]}" width="{e["w"]}" height="{e["h"]}" '
                f'rx="{e["rx"]}" fill="{e["fill"]}" stroke="{e["stroke"]}" '
                f'stroke-width="{e["sw"]}"{dash}{filt}/>'
            )
        elif k == "text":
            cls = "t" + (" tb" if e["bold"] else "") + (" tm" if e["italic"] else "")
            anc = f' text-anchor="{e["anchor"]}"' if e["anchor"] != "start" else ""
            parts.append(
                f'  <text x="{e["x"]}" y="{e["y"]}" class="{cls}" font-size="{svg_pt(e["size"])}" '
                f'fill="{e["fill"]}"{anc}>{esc(e["content"])}</text>'
            )
        elif k == "math":
            weight = "font-weight:700;" if e["bold"] else ""
            style = "font-style:italic;" if e["italic"] else ""
            anc = f'text-anchor="{e["anchor"]}"' if e["anchor"] != "start" else ""
            body = []
            for t, is_sub in e["segs"]:
                if is_sub:
                    body.append(
                        f'<tspan baseline-shift="sub" font-size="{svg_pt(max(9, e["size"]-2))}" '
                        f'font-style="italic">{esc(t)}</tspan>'
                    )
                else:
                    body.append(esc(t))
            parts.append(
                f'  <text x="{e["x"]}" y="{e["y"]}" class="t" font-size="{svg_pt(e["size"])}" '
                f'fill="{e["fill"]}" style="{weight}{style}" {anc}>{"".join(body)}</text>'
            )
        elif k == "image":
            if not asset(e["name"]):
                continue
            if e.get("stroke"):
                parts.append(
                    f'  <rect x="{e["x"]-1}" y="{e["y"]-1}" width="{e["w"]+2}" height="{e["h"]+2}" '
                    f'rx="5" fill="#FFF" stroke="{e["stroke"]}" stroke-width="1.2"/>'
                )
            parts.append(
                f'  <image href="{uri(e["name"])}" x="{e["x"]}" y="{e["y"]}" width="{e["w"]}" '
                f'height="{e["h"]}" preserveAspectRatio="xMidYMid meet"/>'
            )
        elif k == "line":
            mark = ' marker-end="url(#a)"' if e["arrow"] else ""
            parts.append(
                f'  <line x1="{e["x1"]}" y1="{e["y1"]}" x2="{e["x2"]}" y2="{e["y2"]}" '
                f'stroke="{e.get("color","#546E7A")}" stroke-width="{e["sw"]}"{mark}/>'
            )
    parts.append("</svg>")
    out = "\n".join(parts)
    assert "<!--" not in out
    return out


def export_svg_png(svg_text: str, stem: str):
    svg_p = OUT / f"{stem}.svg"
    png_p = OUT / f"{stem}.png"
    svg_p.write_text(svg_text, encoding="utf-8")
    html = OUT / "_qa_v3.html"
    html.write_text(
        "<!DOCTYPE html><html><body style='margin:0;background:#fff'>"
        f"<img src='{svg_p.resolve().as_uri()}' width='{W*2}' height='{H*2}' "
        "style='display:block'/></body></html>",
        encoding="utf-8",
    )
    chrome = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    subprocess.run(
        [chrome, "--headless=new", "--disable-gpu", f"--screenshot={png_p}",
         f"--window-size={W*2},{H*2}", html.resolve().as_uri()],
        check=False, capture_output=True,
    )
    html.unlink(missing_ok=True)
    return svg_p, png_p


def export_pptx(sc: Scene, stem: str, png_p: Path | None):
    SX, SY = 13.333 / W, 7.5 / H

    def X(v): return int(v * SX * 914400)
    def Y(v): return int(v * SY * 914400)
    def WW(v): return max(1, int(v * SX * 914400))
    def HH(v): return max(1, int(v * SY * 914400))

    def style(run, size, bold=False, italic=False, col="#222222", is_sub=False):
        run.font.name = "Helvetica"
        run.font.size = Pt(max(10, float(size)) if not is_sub else max(9, float(size)))
        run.font.bold = bold
        run.font.italic = italic
        run.font.color.rgb = rgb(col)
        if is_sub:
            run._r.get_or_add_rPr().set("baseline", "-25000")

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    slide = prs.slides.add_slide(prs.slide_layouts[6])

    for e in sc.els:
        k = e["kind"]
        if k == "rect":
            sh = slide.shapes.add_shape(
                MSO_SHAPE.ROUNDED_RECTANGLE, X(e["x"]), Y(e["y"]), WW(e["w"]), HH(e["h"])
            )
            sh.fill.solid(); sh.fill.fore_color.rgb = rgb(e["fill"])
            sh.line.color.rgb = rgb(e["stroke"]); sh.line.width = Pt(max(0.75, e["sw"]))
            try:
                sh.adjustments[0] = 0.1
            except Exception:
                pass
            if e["dash"]:
                ln = sh._element.spPr.find(qn("a:ln"))
                if ln is None:
                    ln = etree.SubElement(sh._element.spPr, qn("a:ln"))
                etree.SubElement(ln, qn("a:prstDash")).set("val", "dash")
        elif k == "text":
            tw = max(140, int(len(e["content"]) * e["size"] * 0.75 * PT_TO_SVG))
            xv = e["x"] - tw / 2 if e["anchor"] == "middle" else e["x"]
            yv = e["y"] - e["size"] * PT_TO_SVG - 1
            b = slide.shapes.add_textbox(X(xv), Y(yv), WW(tw), HH(e["size"] * PT_TO_SVG + 12))
            tf = b.text_frame; tf.word_wrap = False
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if e["anchor"] == "middle" else PP_ALIGN.LEFT
            r = p.add_run(); r.text = e["content"]
            style(r, e["size"], e["bold"], e["italic"], e["fill"])
        elif k == "math":
            tw = 440
            xv = e["x"] - tw / 2 if e["anchor"] == "middle" else e["x"]
            yv = e["y"] - e["size"] * PT_TO_SVG - 1
            b = slide.shapes.add_textbox(X(xv), Y(yv), WW(tw), HH(e["size"] * PT_TO_SVG + 14))
            tf = b.text_frame; tf.word_wrap = True
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if e["anchor"] == "middle" else PP_ALIGN.LEFT
            for t, is_sub in e["segs"]:
                r = p.add_run(); r.text = t
                style(r, max(9, e["size"] - 2) if is_sub else e["size"],
                      e["bold"], True if is_sub else e["italic"], e["fill"], is_sub)
        elif k == "image":
            path = asset(e["name"])
            if path:
                slide.shapes.add_picture(str(path), X(e["x"]), Y(e["y"]), WW(e["w"]), HH(e["h"]))
        elif k == "line":
            x1, y1, x2, y2 = e["x1"], e["y1"], e["x2"], e["y2"]
            if abs(x2 - x1) >= abs(y2 - y1):
                left, top, ww, hh = min(x1, x2), y1 - 1.4, max(2, abs(x2 - x1)), 2.8
            else:
                left, top, ww, hh = x1 - 1.4, min(y1, y2), 2.8, max(2, abs(y2 - y1))
            sh = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, X(left), Y(top), WW(ww), HH(hh))
            sh.fill.solid(); sh.fill.fore_color.rgb = rgb(e.get("color", "#546E7A"))
            sh.line.fill.background()

    if png_p and png_p.exists() and png_p.stat().st_size > 1000:
        proof = prs.slides.add_slide(prs.slide_layouts[6])
        proof.shapes.add_picture(str(png_p), Inches(0), Inches(0), Inches(13.333), Inches(7.5))

    pptx_p = OUT / f"{stem}_editable.pptx"
    prs.save(pptx_p)
    return pptx_p


def build() -> Scene:
    """Tight white flowchart: Stage1 steps 1-4 → Stage2 steps 5-8."""
    s = Scene()

    s.text(28, 30, "Fig. 1. SpotTrace: Spot-then-Trace grounded artifact reasoning for AIGI detection",
           size=17, bold=True)
    s.text(28, 50, "compositions/veritas-iclr  ×  looks/sample-card-iclr", size=11, fill="#666666")
    s.rect(1188, 14, 288, 36, "#FFFFFF", "#B0BEC5", rx=8, dash=True, sw=1.2)
    s.text(1204, 36, "🔥 train   ❄ freeze   ⚙ LoRA", size=11, fill="#455A64")

    # ── Stage 1 band (white + soft mint border, NOT gray wash) ──
    s.rect(20, 64, 1460, 340, "#FFFFFF", "#81C784", rx=14, sw=2.0)
    s.step_badge(36, 78, 1, "#2E7D32")
    s.text(84, 102, "Stage 1 · Cold-Start Spot SFT", size=15, bold=True, fill="#1B5E20")

    # Step row Y center ~ 220
    y0 = 130
    # 1 Input
    s.rect(40, y0, 130, 230, "#FAFAFA", "#90A4AE", rx=10)
    s.text(105, y0 + 28, "Input", size=13, bold=True, anchor="middle", fill="#455A64")
    s.image("face_a.png", 57, y0 + 48, 96, 96, stroke="#90A4AE")
    s.text(105, y0 + 168, "Image I", size=13, bold=True, anchor="middle")
    s.text(105, y0 + 196, "query face", size=11, anchor="middle", fill="#666666")

    s.line(170, y0 + 115, 198, y0 + 115)

    # 2 Encoder
    s.rect(198, y0, 170, 230, "#E8F5E9", "#66BB6A", rx=10)
    s.text(283, y0 + 28, "Step 2 · Encode", size=12, bold=True, anchor="middle", fill="#2E7D32")
    s.image("05_frozen_encoder.png", 236, y0 + 44, 94, 70)
    s.text(283, y0 + 136, "CLIP-ViT ❄", size=13, bold=True, anchor="middle", fill="#1B5E20")
    s.rect(218, y0 + 152, 130, 28, "#C8E6C9", "#66A86A", rx=14)
    s.text(283, y0 + 171, "⚙ LoRA 🔥", size=12, bold=True, anchor="middle", fill="#1B5E20")
    s.text(283, y0 + 206, "global features", size=11, anchor="middle", fill="#558B2F")

    s.line(368, y0 + 115, 396, y0 + 115)

    # 3 Region (peach hero)
    s.rect(396, y0, 170, 230, "#FFE0B2", "#EF6C00", rx=10, sw=2.0)
    s.text(481, y0 + 28, "Step 3 · Spot", size=12, bold=True, anchor="middle", fill="#BF360C")
    s.image("03_region_spot.png", 434, y0 + 44, 94, 70)
    s.text(481, y0 + 136, "Region Head 🔥", size=13, bold=True, anchor="middle", fill="#E65100")
    s.math(481, y0 + 168, [("boxes  b", False), ("i", True)], size=13, anchor="middle", fill="#BF360C")
    s.text(481, y0 + 202, "artifact regions", size=11, anchor="middle", fill="#EF6C00")

    s.line(566, y0 + 115, 594, y0 + 115)

    # 4 Trajectories — two columns, icon LEFT reserved, text RIGHT
    s.rect(594, y0, 520, 230, "#FFF8E1", "#C4A090", rx=10, dash=True, sw=1.6)
    s.text(614, y0 + 26, "Step 4 · SFT trajectories  (Spot → Think → Answer)", size=12, bold=True, fill="#5D4037")

    # good
    s.rect(610, y0 + 42, 240, 170, "#E8F5E9", "#66BB6A", rx=8)
    s.image("face_b.png", 622, y0 + 56, 52, 52, stroke="#66BB6A")
    s.text(688, y0 + 72, "✓ precise", size=13, bold=True, fill="#2E7D32")
    s.text(688, y0 + 96, "<spot> eyes", size=11, fill="#1B5E20")
    s.text(622, y0 + 128, "<think> blending halo", size=11, fill="#333333")
    s.text(622, y0 + 150, "<answer> Fake", size=12, bold=True, fill="#C62828")
    s.math(622, y0 + 178, [("L", False), ("sft", True), ("  keep", False)], size=12, fill="#2E7D32")
    s.text(622, y0 + 200, "", size=10)  # spacer noop via nothing

    # bad
    s.rect(862, y0 + 42, 240, 170, "#FFEBEE", "#EF9A9A", rx=8)
    s.image("face_c.png", 874, y0 + 56, 52, 52, stroke="#EF9A9A")
    s.text(940, y0 + 72, "✗ vague", size=13, bold=True, fill="#C62828")
    s.text(940, y0 + 96, "<spot> ?", size=11, fill="#B71C1C")
    s.text(874, y0 + 128, "<think> looks odd", size=11, fill="#333333")
    s.text(874, y0 + 150, "<answer> Fake", size=12, bold=True, fill="#C62828")
    s.text(874, y0 + 180, "down-weight / drop", size=11, fill="#8D6E63")

    s.line(1114, y0 + 115, 1142, y0 + 115)

    # 5 Cold policy
    s.rect(1142, y0, 318, 230, "#FFF3E0", "#FFB74D", rx=10, sw=1.8)
    s.text(1301, y0 + 28, "Step 5 · Cold policy", size=12, bold=True, anchor="middle", fill="#E65100")
    s.image("01_policy_robot.png", 1236, y0 + 48, 110, 110)
    s.text(1301, y0 + 178, "SpotTrace-SFT 🔥", size=14, bold=True, anchor="middle", fill="#BF360C")
    s.text(1301, y0 + 206, "hand off → Stage 2", size=12, bold=True, anchor="middle", fill="#6D4C41")

    # connector Stage1 → Stage2
    s.line(750, 404, 750, 434, color="#546E7A", sw=2.0)

    # ── Stage 2 ──
    s.rect(20, 434, 1460, 366, "#FFFFFF", "#7E57C2", rx=14, sw=2.0)
    s.step_badge(36, 448, 2, "#5E35B1")
    s.text(84, 472, "Stage 2 · Trace-GRPO (region-grounded group RL)", size=15, bold=True, fill="#4527A0")

    y1 = 492
    # Policy in
    s.rect(40, y1, 140, 280, "#FFE0B2", "#FFB74D", rx=10)
    s.text(110, y1 + 26, "From SFT", size=12, bold=True, anchor="middle", fill="#E65100")
    s.image("01_policy_robot.png", 53, y1 + 48, 114, 114)
    s.text(110, y1 + 186, "Policy 🔥", size=13, bold=True, anchor="middle", fill="#BF360C")
    s.text(110, y1 + 216, "SpotTrace-SFT", size=11, anchor="middle", fill="#6D4C41")
    s.text(110, y1 + 248, "Step 6", size=12, bold=True, anchor="middle", fill="#E65100")

    s.line(180, y1 + 140, 208, y1 + 140)

    # Group rollouts
    s.rect(208, y1, 620, 280, "#E3F2FD", "#64B5F6", rx=10, dash=True, sw=1.6)
    s.text(228, y1 + 26, "Step 7 · Group rollouts", size=13, bold=True, fill="#1565C0")
    s.math(430, y1 + 26, [("o", False), ("1", True), (" … ", False), ("o", False), ("G", True)],
           size=13, fill="#0D47A1")

    samples = [
        ("face_a.png", "bbox IoU ↑", True, "1"),
        ("face_c.png", "missed ear", False, "2"),
        ("face_b.png", "format OK", True, "3"),
    ]
    for i, (face, tag, ok, idx) in enumerate(samples):
        x = 228 + i * 195
        fill = "#E8F5E9" if ok else "#FFEBEE"
        stroke = "#66BB6A" if ok else "#EF9A9A"
        s.rect(x, y1 + 48, 180, 210, fill, stroke, rx=8)
        # icon top reserved band
        s.image(face, x + 14, y1 + 60, 48, 48, stroke=stroke)
        s.math(x + 78, y1 + 88, [("o", False), (idx, True)], size=14, fill="#222222")
        s.text(x + 130, y1 + 88, "✓" if ok else "✗", size=16, bold=True,
               fill="#2E7D32" if ok else "#C62828")
        # text below icons — clear of images
        s.text(x + 14, y1 + 130, "<think> local cue", size=11, fill="#333333")
        s.text(x + 14, y1 + 156, tag, size=12, bold=True, fill="#333333")
        s.text(x + 14, y1 + 184, "<answer> …", size=11, fill="#555555")
        s.text(x + 14, y1 + 210, "</answer>", size=11, fill="#555555")
        s.text(x + 14, y1 + 236, "sampled path", size=11, fill="#78909C")

    s.line(828, y1 + 140, 856, y1 + 140)

    # Reward
    s.rect(856, y1, 300, 280, "#E8F5E9", "#66BB6A", rx=10, dash=True, sw=1.8)
    s.text(1006, y1 + 28, "Step 8 · Trace reward", size=13, bold=True, anchor="middle", fill="#2E7D32")
    s.image("04_reward_medal.png", 960, y1 + 44, 72, 72)
    s.math(876, y1 + 140, [
        ("R", False), ("=", False), ("R", False), ("acc", True),
        ("+", False), ("R", False), ("iou", True),
        ("+", False), ("R", False), ("fmt", True),
    ], size=13, fill="#1B5E20")
    s.text(876, y1 + 172, "• Acc · label match", size=12, fill="#333333")
    s.text(876, y1 + 198, "• IoU · box vs GT", size=12, fill="#333333")
    s.text(876, y1 + 224, "• Fmt · spot/think/answer", size=12, fill="#333333")
    s.rect(876, y1 + 244, 260, 24, "#C8E6C9", "#66A86A", rx=6)
    s.math(1006, y1 + 261, [("A", False), ("i", True), (" ← normalize R", False)],
           size=11, anchor="middle", fill="#1B5E20")

    s.line(1156, y1 + 140, 1184, y1 + 140)

    # Final
    s.rect(1184, y1, 276, 180, "#C8E6C9", "#43A047", rx=10, sw=2.0)
    s.text(1322, y1 + 28, "Output · SpotTrace", size=13, bold=True, anchor="middle", fill="#1B5E20")
    s.image("02_spottrace_robot.png", 1254, y1 + 42, 120, 100)
    s.text(1322, y1 + 160, "Trace-GRPO policy 🔥", size=12, bold=True, anchor="middle", fill="#2E7D32")

    s.rect(1184, y1 + 196, 276, 84, "#FFFFFF", "#9E9E9E", rx=10, dash=True)
    s.text(1322, y1 + 228, "Reference ❄", size=13, bold=True, anchor="middle", fill="#616161")
    s.math(1322, y1 + 258, [("KL", False), ("(π ‖ π", False), ("ref", True), (")", False)],
           size=12, anchor="middle", fill="#616161")

    return s


def main():
    sc = build()
    stem = "spottrace_framework"
    svg = to_svg(sc)
    svg_p, png_p = export_svg_png(svg, stem)
    pptx_p = export_pptx(sc, stem, png_p if png_p.exists() else None)
    print("SVG", svg_p.stat().st_size)
    print("PNG", png_p.stat().st_size if png_p.exists() else 0)
    print("PPTX", pptx_p.stat().st_size)


if __name__ == "__main__":
    main()
