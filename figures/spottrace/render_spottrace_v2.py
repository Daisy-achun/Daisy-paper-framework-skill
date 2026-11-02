#!/usr/bin/env python3
"""SpotTrace Fig.1 v2 — with matted product icons (veritas-iclr × sample-card-iclr)."""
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
W, H = 1480, 820


def asset_path(name: str) -> Path | None:
    for d in (ICONS, CHIPS):
        p = d / name
        if p.exists():
            return p
    return None


def uri(name: str) -> str:
    p = asset_path(name)
    assert p is not None, name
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

    def line(self, x1, y1, x2, y2, sw=1.6, color="#455A64", arrow=True):
        self.els.append(dict(kind="line", x1=x1, y1=y1, x2=x2, y2=y2,
                             sw=sw, color=color, arrow=arrow))


def to_svg(sc: Scene) -> str:
    parts = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        '''  <defs>
    <marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M0 0 L10 5 L0 10 z" fill="#455A64"/>
    </marker>
    <filter id="sh"><feDropShadow dx="0" dy="1.5" stdDeviation="1.6" flood-opacity="0.14"/></filter>
    <style>.t{font-family:Helvetica,Arial,sans-serif}.tb{font-weight:700}.tm{font-style:italic}</style>
  </defs>''',
        f'  <rect width="{W}" height="{H}" fill="#FFFFFF"/>',
    ]
    for e in sc.els:
        k = e["kind"]
        if k == "rect":
            dash = ' stroke-dasharray="7 4"' if e["dash"] else ""
            filt = ' filter="url(#sh)"' if e["w"] >= 160 else ""
            parts.append(
                f'  <rect x="{e["x"]}" y="{e["y"]}" width="{e["w"]}" height="{e["h"]}" '
                f'rx="{e["rx"]}" fill="{e["fill"]}" stroke="{e["stroke"]}" '
                f'stroke-width="{e["sw"]}"{dash}{filt}/>'
            )
        elif k == "text":
            cls = "t" + (" tb" if e["bold"] else "") + (" tm" if e["italic"] else "")
            anc = f' text-anchor="{e["anchor"]}"' if e["anchor"] != "start" else ""
            parts.append(
                f'  <text x="{e["x"]}" y="{e["y"]}" class="{cls}" font-size="{e["size"]}" '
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
                        f'<tspan baseline-shift="sub" font-size="{max(9, e["size"]-3)}" '
                        f'font-style="italic">{esc(t)}</tspan>'
                    )
                else:
                    body.append(esc(t))
            parts.append(
                f'  <text x="{e["x"]}" y="{e["y"]}" class="t" font-size="{e["size"]}" '
                f'fill="{e["fill"]}" style="{weight}{style}" {anc}>{"".join(body)}</text>'
            )
        elif k == "image":
            if asset_path(e["name"]) is None:
                continue
            if e.get("stroke"):
                parts.append(
                    f'  <rect x="{e["x"]-2}" y="{e["y"]-2}" width="{e["w"]+4}" height="{e["h"]+4}" '
                    f'rx="6" fill="#FFFFFF" stroke="{e["stroke"]}" stroke-width="1.4"/>'
                )
            parts.append(
                f'  <image href="{uri(e["name"])}" x="{e["x"]}" y="{e["y"]}" width="{e["w"]}" '
                f'height="{e["h"]}" preserveAspectRatio="xMidYMid meet"/>'
            )
        elif k == "line":
            mark = ' marker-end="url(#a)"' if e["arrow"] else ""
            parts.append(
                f'  <line x1="{e["x1"]}" y1="{e["y1"]}" x2="{e["x2"]}" y2="{e["y2"]}" '
                f'stroke="{e.get("color", "#455A64")}" stroke-width="{e["sw"]}"{mark}/>'
            )
    parts.append("</svg>")
    assert "<!--" not in "\n".join(parts)
    return "\n".join(parts)


def export_svg_png(svg_text: str, stem: str):
    svg_p = OUT / f"{stem}.svg"
    png_p = OUT / f"{stem}.png"
    svg_p.write_text(svg_text, encoding="utf-8")
    html = OUT / "_qa_v2.html"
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
        run.font.size = Pt(max(10, size) if not is_sub else max(8, size))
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
            sh.line.color.rgb = rgb(e["stroke"]); sh.line.width = Pt(e["sw"])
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
            tw = max(90, int(len(e["content"]) * e["size"] * 0.56))
            xv = e["x"] - tw / 2 if e["anchor"] == "middle" else e["x"]
            yv = e["y"] - e["size"] - 2
            b = slide.shapes.add_textbox(X(xv), Y(yv), WW(tw), HH(e["size"] + 12))
            p = b.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if e["anchor"] == "middle" else PP_ALIGN.LEFT
            r = p.add_run(); r.text = e["content"]
            style(r, e["size"], e["bold"], e["italic"], e["fill"])
        elif k == "math":
            tw = 340
            xv = e["x"] - tw / 2 if e["anchor"] == "middle" else e["x"]
            yv = e["y"] - e["size"] - 2
            b = slide.shapes.add_textbox(X(xv), Y(yv), WW(tw), HH(e["size"] + 14))
            p = b.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if e["anchor"] == "middle" else PP_ALIGN.LEFT
            for t, is_sub in e["segs"]:
                r = p.add_run(); r.text = t
                style(r, max(8, e["size"] - 3) if is_sub else e["size"],
                      e["bold"], True if is_sub else e["italic"], e["fill"], is_sub)
        elif k == "image":
            path = asset_path(e["name"])
            if path:
                slide.shapes.add_picture(str(path), X(e["x"]), Y(e["y"]), WW(e["w"]), HH(e["h"]))
        elif k == "line":
            x1, y1, x2, y2 = e["x1"], e["y1"], e["x2"], e["y2"]
            if abs(x2 - x1) >= abs(y2 - y1):
                left, top, ww, hh = min(x1, x2), y1 - 1.3, max(2, abs(x2 - x1)), 2.6
            else:
                left, top, ww, hh = x1 - 1.3, min(y1, y2), 2.6, max(2, abs(y2 - y1))
            sh = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, X(left), Y(top), WW(ww), HH(hh))
            sh.fill.solid(); sh.fill.fore_color.rgb = rgb(e.get("color", "#455A64"))
            sh.line.fill.background()

    if png_p and png_p.exists() and png_p.stat().st_size > 1000:
        proof = prs.slides.add_slide(prs.slide_layouts[6])
        proof.shapes.add_picture(str(png_p), Inches(0), Inches(0), Inches(13.333), Inches(7.5))

    pptx_p = OUT / f"{stem}_editable.pptx"
    prs.save(pptx_p)
    return pptx_p


def build() -> Scene:
    s = Scene()

    # Title
    s.text(28, 30, "Fig. 1. SpotTrace: Spot-then-Trace grounded artifact reasoning for AIGI detection",
           size=17, bold=True)
    s.text(28, 52, "compositions/veritas-iclr  ×  looks/sample-card-iclr   ·   icons: green-screen → 抠图",
           size=11, fill="#666666")
    s.rect(1188, 14, 268, 40, "#FAFAFA", "#BDBDBD", rx=8, dash=True, sw=1.2)
    s.text(1208, 38, "🔥 train   ❄ freeze   ⚙ LoRA", size=12, fill="#444444")

    # ════════ Stage 1 ════════
    s.rect(18, 64, 1444, 350, "#F3F3F3", "#C8C8C8", rx=14, sw=1.6)
    s.text(40, 92, "Stage 1 · Pattern-Guided Cold-Start (Spot SFT)", size=15, bold=True, fill="#37474F")

    # Input
    s.image("face_a.png", 44, 120, 86, 86, stroke="#90A4AE")
    s.text(87, 228, "Image I", size=13, bold=True, anchor="middle")

    s.line(140, 163, 172, 163)

    # Frozen encoder card with icon
    s.rect(172, 112, 168, 130, "#E8F5E9", "#66A86A", rx=10)
    s.image("05_frozen_encoder.png", 214, 122, 84, 56)
    s.text(256, 196, "CLIP-ViT ❄", size=13, bold=True, anchor="middle", fill="#2E7D32")
    s.rect(196, 208, 120, 24, "#C8E6C9", "#66A86A", rx=12)
    s.text(256, 225, "⚙ LoRA 🔥", size=12, bold=True, anchor="middle", fill="#1B5E20")

    s.line(340, 163, 372, 163)

    # Region head — peach hero + magnifier icon
    s.rect(372, 112, 168, 130, "#FFE0B2", "#EF6C00", rx=10, sw=2.0)
    s.image("03_region_spot.png", 414, 120, 84, 64)
    s.text(456, 202, "Region Head 🔥", size=13, bold=True, anchor="middle", fill="#BF360C")
    s.math(456, 226, [("boxes  b", False), ("i", True)], size=12, anchor="middle", fill="#E65100")

    s.line(540, 163, 572, 163)

    # Trajectory panel
    s.rect(572, 108, 560, 280, "#F8EDE4", "#C4A090", rx=12, dash=True, sw=1.6)
    s.text(592, 132, "SFT trajectories  ·  Spot → Think → Answer", size=13, bold=True, fill="#5D4037")

    # good card
    s.rect(592, 148, 250, 220, "#E8F5E9", "#66BB6A", rx=10)
    s.image("face_b.png", 608, 164, 56, 56, stroke="#66BB6A")
    s.text(680, 186, "✓ precise", size=13, bold=True, fill="#2E7D32")
    s.text(680, 208, "<spot> eyes", size=12, fill="#1B5E20")
    s.text(608, 242, "<think> blending halo", size=12, fill="#333333")
    s.text(608, 266, "near cheek</think>", size=12, fill="#333333")
    s.text(608, 296, "<answer> Fake </answer>", size=13, bold=True, fill="#C62828")
    s.math(608, 328, [("L", False), ("sft", True), ("  preference keep", False)],
           size=12, fill="#2E7D32")

    # bad card
    s.rect(860, 148, 250, 220, "#FFEBEE", "#EF9A9A", rx=10)
    s.image("face_c.png", 876, 164, 56, 56, stroke="#EF9A9A")
    s.text(948, 186, "✗ vague", size=13, bold=True, fill="#C62828")
    s.text(948, 208, "<spot> ?", size=12, fill="#B71C1C")
    s.text(876, 242, "<think> looks odd", size=12, fill="#333333")
    s.text(876, 266, "</think>", size=12, fill="#333333")
    s.text(876, 296, "<answer> Fake </answer>", size=13, bold=True, fill="#C62828")
    s.text(876, 328, "down-weighted / drop", size=12, fill="#8D6E63")

    s.line(1132, 220, 1168, 220)

    # Cold-started policy with blue robot
    s.rect(1168, 130, 268, 230, "#FFF3E0", "#FFB74D", rx=12, sw=1.8)
    s.image("01_policy_robot.png", 1242, 146, 120, 120)
    s.text(1302, 286, "Cold-started Policy 🔥", size=13, bold=True, anchor="middle", fill="#E65100")
    s.text(1302, 312, "SpotTrace-SFT", size=13, bold=True, anchor="middle", fill="#BF360C")
    s.text(1302, 338, "pattern injection done", size=12, anchor="middle", fill="#6D4C41")

    # ════════ Stage 2 ════════
    s.rect(18, 430, 1444, 372, "#F3F3F3", "#C8C8C8", rx=14, sw=1.6)
    s.text(40, 458, "Stage 2 · Trace-GRPO (region-grounded group RL)", size=15, bold=True, fill="#37474F")

    # Policy mini
    s.rect(40, 480, 130, 150, "#FFE0B2", "#FFB74D", rx=10)
    s.image("01_policy_robot.png", 58, 492, 94, 94)
    s.text(105, 608, "Policy 🔥", size=13, bold=True, anchor="middle", fill="#E65100")

    s.line(170, 555, 200, 555)

    # Group rollouts
    s.rect(200, 478, 640, 290, "#E3F2FD", "#64B5F6", rx=12, dash=True, sw=1.6)
    s.text(220, 506, "Group rollouts", size=13, bold=True, fill="#1565C0")
    s.math(360, 506, [("o", False), ("1", True), ("  …  ", False), ("o", False), ("G", True)],
           size=13, fill="#0D47A1")

    samples = [
        ("face_a.png", "bbox IoU ↑", True, "1"),
        ("face_c.png", "missed ear", False, "2"),
        ("face_b.png", "format OK", True, "3"),
    ]
    for i, (face, tag, ok, idx) in enumerate(samples):
        x = 220 + i * 200
        fill = "#E8F5E9" if ok else "#FFEBEE"
        stroke = "#66BB6A" if ok else "#EF9A9A"
        s.rect(x, 524, 180, 220, fill, stroke, rx=10)
        s.image(face, x + 16, 540, 52, 52, stroke=stroke)
        s.image("03_region_spot.png", x + 100, 536, 56, 48)
        s.math(x + 20, 616, [("o", False), (idx, True)], size=14, fill="#222")
        s.text(x + 70, 616, "✓" if ok else "✗", size=16, bold=True,
               fill="#2E7D32" if ok else "#C62828")
        s.text(x + 16, 644, "<think> local cue", size=12, fill="#333")
        s.text(x + 16, 668, tag, size=12, bold=True, fill="#333")
        s.text(x + 16, 696, "<answer> …", size=12, fill="#555")
        s.text(x + 16, 720, "</answer>", size=12, fill="#555")

    s.line(840, 620, 872, 620)

    # Reward sidebar with medal
    s.rect(872, 478, 300, 290, "#E8F5E9", "#66BB6A", rx=12, dash=True, sw=2.0)
    s.image("04_reward_medal.png", 980, 490, 72, 72)
    s.text(1022, 580, "Trace reward", size=14, bold=True, anchor="middle", fill="#2E7D32")
    s.math(892, 612, [("R", False), ("=", False), ("R", False), ("acc", True),
                      ("+", False), ("R", False), ("iou", True),
                      ("+", False), ("R", False), ("fmt", True)], size=13, fill="#1B5E20")
    s.text(892, 644, "• Acc · Real / Fake match", size=12, fill="#333")
    s.text(892, 668, "• IoU · box vs GT", size=12, fill="#333")
    s.text(892, 692, "• Fmt · spot / think / answer", size=12, fill="#333")
    s.rect(892, 710, 260, 42, "#C8E6C9", "#66A86A", rx=8)
    s.math(1022, 736, [("A", False), ("i", True), (" ← normalize R", False)],
           size=12, anchor="middle", fill="#1B5E20")

    s.line(1172, 620, 1204, 620)

    # Final SpotTrace robot
    s.rect(1204, 478, 232, 200, "#C8E6C9", "#43A047", rx=12, sw=2.0)
    s.image("02_spottrace_robot.png", 1254, 490, 132, 132)
    s.text(1320, 640, "SpotTrace 🔥", size=15, bold=True, anchor="middle", fill="#1B5E20")
    s.text(1320, 664, "Trace-GRPO policy", size=12, anchor="middle", fill="#2E7D32")

    s.rect(1204, 692, 232, 68, "#EEEEEE", "#9E9E9E", rx=10, dash=True)
    s.text(1320, 720, "Reference ❄", size=13, bold=True, anchor="middle", fill="#616161")
    s.math(1320, 744, [("KL", False), ("(π ‖ π", False), ("ref", True), (")", False)],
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
