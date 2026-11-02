#!/usr/bin/env python3
"""Veritas Fig.1/Fig.3 — paper-faithful two-stage pipeline.

Style: compositions/veritas-iclr × looks/sample-card-iclr
QA: white bg, no text/icon overlap, numbered steps + connectors, pt↔SVG scale.
"""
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
ICONS = ROOT / "icons"
CHIPS = ROOT / "chips"
W, H = 1520, 860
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

    def badge(self, x, y, label, fill="#37474F"):
        bw = 34 if len(str(label)) <= 1 else 44
        self.rect(x, y, bw, 34, fill, fill, rx=17, sw=0)
        self.text(x + bw / 2, y + 23, str(label), size=12, bold=True,
                  fill="#FFFFFF", anchor="middle")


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
            filt = ' filter="url(#sh)"' if e["w"] >= 110 and e["fill"] != "#FFFFFF" else ""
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
    html = OUT / "_qa.html"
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
            tw = 480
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
    """Faithful to Veritas Fig.3 two-stage training pipeline."""
    s = Scene()

    s.text(24, 28, "Fig. 1. Veritas: Pattern-aware reasoning for generalizable deepfake detection",
           size=17, bold=True)
    s.text(24, 48, "Paper-faithful  ·  compositions/veritas-iclr  ×  looks/sample-card-iclr",
           size=11, fill="#666666")
    s.rect(1200, 12, 296, 36, "#FFFFFF", "#B0BEC5", rx=8, dash=True)
    s.text(1216, 34, "🔥 train   ❄ freeze   pattern tags", size=11, fill="#455A64")

    # ════════ Stage 1 ════════
    s.rect(18, 60, 1484, 360, "#FFFFFF", "#66BB6A", rx=14, sw=2.0)
    s.badge(34, 74, "1", "#2E7D32")
    s.text(88, 96, "Stage 1 · Pattern-Guided Cold-Start", size=15, bold=True, fill="#1B5E20")

    y = 118
    # D1 SFT set
    s.rect(36, y, 250, 270, "#FFF8E1", "#C4A090", rx=10, dash=True)
    s.text(161, y + 26, "①  D₁ SFT Set (36K)", size=13, bold=True, anchor="middle", fill="#5D4037")
    s.image("veritas_face_a.png", 52, y + 44, 56, 56, stroke="#A1887F")
    s.image("veritas_face_b.png", 118, y + 44, 56, 56, stroke="#A1887F")
    s.text(52, y + 122, "<fast> <planning>", size=11, fill="#5D4037")
    s.text(52, y + 146, "<reasoning> <reflection>", size=11, fill="#5D4037")
    s.text(52, y + 170, "<answer> Fake/Real", size=11, bold=True, fill="#5D4037")
    s.rect(52, y + 196, 218, 52, "#FFFFFF", "#BCAAA4", rx=8)
    s.text(161, y + 218, "Semi-auto annotation", size=12, bold=True, anchor="middle", fill="#6D4C41")
    s.text(161, y + 240, "pattern templates", size=11, anchor="middle", fill="#8D6E63")

    s.line(286, y + 135, 312, y + 135)

    # Pattern Injection
    s.rect(312, y, 200, 270, "#C8E6C9", "#66A86A", rx=10)
    s.text(412, y + 26, "② Pattern Injection", size=12, bold=True, anchor="middle", fill="#1B5E20")
    s.image("01_base_robot.png", 362, y + 44, 100, 100)
    s.text(412, y + 162, "Base Model", size=13, bold=True, anchor="middle", fill="#2E7D32")
    s.math(412, y + 192, [("L", False), ("1", True), ("  SFT 🔥", False)],
           size=13, anchor="middle", fill="#1B5E20")
    s.text(412, y + 222, "→ Initial Policy", size=12, bold=True, anchor="middle", fill="#33691E")
    s.text(412, y + 250, "format / tags", size=11, anchor="middle", fill="#558B2F")

    s.line(512, y + 135, 538, y + 135)

    # MiPO preference cards
    s.rect(538, y, 520, 270, "#FBE9E7", "#E57373", rx=10, dash=True)
    s.text(558, y + 26, "③ MiPO Set D₂ (3K) · Reasoning Alignment", size=12, bold=True, fill="#BF360C")

    # non-pref
    s.rect(554, y + 48, 240, 200, "#FFEBEE", "#EF9A9A", rx=8)
    s.image("veritas_face_c.png", 568, y + 62, 48, 48, stroke="#EF9A9A")
    s.text(628, y + 78, "✗ non-pref", size=13, bold=True, fill="#C62828")
    s.text(628, y + 102, "inexact / vague", size=11, fill="#B71C1C")
    s.text(568, y + 130, "recitation-like CoT", size=11, fill="#333333")
    s.text(568, y + 156, "sampled from policy", size=11, fill="#666666")
    s.text(568, y + 190, "down-weight", size=12, bold=True, fill="#C62828")
    s.text(568, y + 220, "mixed negatives", size=11, fill="#8D6E63")

    # pref
    s.rect(806, y + 48, 236, 200, "#E8F5E9", "#66BB6A", rx=8)
    s.image("veritas_face_a.png", 820, y + 62, 48, 48, stroke="#66BB6A")
    s.text(880, y + 78, "✓ preference", size=13, bold=True, fill="#2E7D32")
    s.text(880, y + 102, "human annotated", size=11, fill="#1B5E20")
    s.text(820, y + 130, "precise fine-grained", size=11, fill="#333333")
    s.text(820, y + 156, "e.g. iris distortion", size=11, fill="#555555")
    s.math(820, y + 190, [("L", False), ("2", True), ("  MiPO 🔥", False)], size=13, fill="#2E7D32")
    s.text(820, y + 220, "align reasoning", size=11, fill="#558B2F")

    s.line(1058, y + 135, 1084, y + 135)

    # Cold-started model
    s.rect(1084, y, 394, 270, "#FFE0B2", "#EF6C00", rx=10, sw=2.0)
    s.text(1281, y + 28, "④ Cold-started Model", size=14, bold=True, anchor="middle", fill="#E65100")
    s.image("02_cold_robot.png", 1220, y + 52, 122, 122)
    s.text(1281, y + 198, "SFT + MiPO done 🔥", size=13, bold=True, anchor="middle", fill="#BF360C")
    s.text(1281, y + 226, "reasoning foundation", size=12, anchor="middle", fill="#6D4C41")
    s.text(1281, y + 252, "→ hand off to Stage 2", size=12, bold=True, anchor="middle", fill="#5D4037")

    # connector
    s.line(760, 420, 760, 448, sw=2.2)

    # ════════ Stage 2 ════════
    s.rect(18, 448, 1484, 392, "#FFFFFF", "#7E57C2", rx=14, sw=2.0)
    s.badge(34, 462, "2", "#5E35B1")
    s.text(88, 484, "Stage 2 · Pattern-Aware Group Relative Policy Optimization (P-GRPO)",
           size=14, bold=True, fill="#4527A0")

    y2 = 504
    # D3
    s.rect(36, y2, 200, 300, "#E3F2FD", "#64B5F6", rx=10, dash=True)
    s.text(136, y2 + 26, "⑤  D₃ P-GRPO", size=12, bold=True, anchor="middle", fill="#1565C0")
    s.text(136, y2 + 50, "customizable set", size=11, anchor="middle", fill="#1976D2")
    s.image("veritas_face_b.png", 58, y2 + 70, 64, 64, stroke="#64B5F6")
    s.image("veritas_face_c.png", 136, y2 + 70, 64, 64, stroke="#64B5F6")
    s.text(136, y2 + 160, "Fake / Real faces", size=12, bold=True, anchor="middle", fill="#0D47A1")
    s.text(136, y2 + 190, "~9K samples", size=11, anchor="middle", fill="#455A64")
    s.text(136, y2 + 220, "in-domain only", size=11, anchor="middle", fill="#546E7A")
    s.text(136, y2 + 256, "community can extend", size=11, anchor="middle", fill="#78909C")

    s.line(236, y2 + 150, 262, y2 + 150)

    # Online sampling group
    s.rect(262, y2, 560, 300, "#EDE7F6", "#9575CD", rx=10, dash=True)
    s.text(282, y2 + 26, "⑥ Online sampling from Cold-started Model", size=12, bold=True, fill="#6A1B9A")
    s.math(700, y2 + 26, [("O", False), ("1", True), ("…", False), ("O", False), ("G", True)],
           size=12, fill="#4A148C")

    # three rollout cards
    for i, (face, tag, ok, idx) in enumerate([
        ("veritas_face_a.png", "correct + plan", True, "1"),
        ("veritas_face_b.png", "wrong answer", False, "2"),
        ("veritas_face_c.png", "good reflection", True, "3"),
    ]):
        x = 278 + i * 175
        fill = "#E8F5E9" if ok else "#FFEBEE"
        stroke = "#66BB6A" if ok else "#EF9A9A"
        s.rect(x, y2 + 52, 164, 224, fill, stroke, rx=8)
        s.image(face, x + 12, y2 + 64, 48, 48, stroke=stroke)
        s.math(x + 74, y2 + 92, [("O", False), (idx, True)], size=14, fill="#222222")
        s.text(x + 120, y2 + 92, "✓" if ok else "✗", size=15, bold=True,
               fill="#2E7D32" if ok else "#C62828")
        s.text(x + 12, y2 + 132, "<reasoning>…", size=11, fill="#333333")
        s.text(x + 12, y2 + 158, tag, size=12, bold=True, fill="#333333")
        s.text(x + 12, y2 + 186, "<answer>…", size=11, fill="#555555")
        s.math(x + 12, y2 + 218, [("R", False), (idx, True)], size=13, fill="#4527A0")
        s.text(x + 12, y2 + 248, "group reward", size=11, fill="#78909C")

    s.line(822, y2 + 150, 848, y2 + 150)

    # Reward sidebar
    s.rect(848, y2, 320, 300, "#E8F5E9", "#66BB6A", rx=10, dash=True, sw=1.8)
    s.image("04_reward.png", 960, y2 + 16, 64, 64)
    s.text(1008, y2 + 96, "⑦ Pattern-aware rewards", size=12, bold=True, anchor="middle", fill="#2E7D32")
    s.math(868, y2 + 126, [
        ("R", False), ("=", False), ("R", False), ("pat", True),
        ("+", False), ("R", False), ("ref", True),
        ("+", False), ("R", False), ("fmt", True),
    ], size=13, fill="#1B5E20")
    s.text(868, y2 + 158, "• Pattern: plan / reflect if correct", size=11, fill="#333333")
    s.text(868, y2 + 184, "• Reflection: novelty score", size=11, fill="#333333")
    s.text(868, y2 + 210, "• Format: valid <tag> schema", size=11, fill="#333333")
    s.rect(868, y2 + 232, 280, 50, "#C8E6C9", "#66A86A", rx=8)
    s.text(1008, y2 + 252, "Group advantage", size=12, bold=True, anchor="middle", fill="#1B5E20")
    s.math(1008, y2 + 274, [("A", False), ("i", True), (" ← normalize R", False)],
           size=11, anchor="middle", fill="#1B5E20")

    s.line(1168, y2 + 150, 1194, y2 + 150)

    # Veritas final
    s.rect(1194, y2, 284, 220, "#C8E6C9", "#43A047", rx=10, sw=2.0)
    s.text(1336, y2 + 28, "⑧ Veritas 🔥", size=15, bold=True, anchor="middle", fill="#1B5E20")
    s.image("03_veritas_robot.png", 1270, y2 + 44, 132, 120)
    s.math(1336, y2 + 184, [("L", False), ("3", True), ("  P-GRPO", False)],
           size=13, anchor="middle", fill="#2E7D32")
    s.text(1336, y2 + 210, "pattern incentivization", size=11, anchor="middle", fill="#33691E")

    s.rect(1194, y2 + 236, 284, 64, "#FFFFFF", "#9E9E9E", rx=10, dash=True)
    s.text(1336, y2 + 262, "detect + explain", size=12, bold=True, anchor="middle", fill="#455A64")
    s.text(1336, y2 + 286, "generalizable deepfake", size=11, anchor="middle", fill="#78909C")

    return s


def main():
    sc = build()
    stem = "veritas_framework"
    svg = to_svg(sc)
    svg_p, png_p = export_svg_png(svg, stem)
    pptx_p = export_pptx(sc, stem, png_p if png_p.exists() else None)
    print("SVG", svg_p.stat().st_size)
    print("PNG", png_p.stat().st_size if png_p.exists() else 0)
    print("PPTX", pptx_p.stat().st_size)
    (OUT / "DELIVERY.md").write_text(
        "Veritas framework figure\n"
        "Style: compositions/veritas-iclr × looks/sample-card-iclr (paper-faithful Fig.3)\n"
        "Stages: Cold-Start (SFT L1 + MiPO L2) → P-GRPO (R_pat+R_ref+R_fmt)\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
