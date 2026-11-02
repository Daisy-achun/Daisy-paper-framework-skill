#!/usr/bin/env python3
"""Veritas forensics project Fig — redraw v2 (paper Fig.3 faithful, cleaner QA)."""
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
W, H = 1560, 880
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

    def line(self, x1, y1, x2, y2, sw=2.0, color="#455A64", arrow=True):
        self.els.append(dict(kind="line", x1=x1, y1=y1, x2=x2, y2=y2,
                             sw=sw, color=color, arrow=arrow))

    def badge(self, x, y, label, fill):
        bw = 36 if len(str(label)) <= 1 else 48
        self.rect(x, y, bw, 36, fill, fill, rx=18, sw=0)
        self.text(x + bw / 2, y + 24, str(label), size=13, bold=True,
                  fill="#FFFFFF", anchor="middle")


def to_svg(sc: Scene) -> str:
    parts = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        '''  <defs>
    <marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M0 0 L10 5 L0 10 z" fill="#455A64"/>
    </marker>
    <filter id="sh"><feDropShadow dx="0" dy="1" stdDeviation="1.1" flood-opacity="0.11"/></filter>
    <style>.t{font-family:Helvetica,Arial,sans-serif}.tb{font-weight:700}.tm{font-style:italic}</style>
  </defs>''',
        f'  <rect width="{W}" height="{H}" fill="#FFFFFF"/>',
    ]
    for e in sc.els:
        k = e["kind"]
        if k == "rect":
            dash = ' stroke-dasharray="6 4"' if e["dash"] else ""
            filt = ' filter="url(#sh)"' if e["w"] >= 100 and e["fill"] != "#FFFFFF" else ""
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
                f'stroke="{e.get("color","#455A64")}" stroke-width="{e["sw"]}"{mark}/>'
            )
    parts.append("</svg>")
    out = "\n".join(parts)
    assert "<!--" not in out
    return out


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
            tw = max(150, int(len(e["content"]) * e["size"] * 0.78 * PT_TO_SVG))
            xv = e["x"] - tw / 2 if e["anchor"] == "middle" else e["x"]
            yv = e["y"] - e["size"] * PT_TO_SVG - 1
            b = slide.shapes.add_textbox(X(xv), Y(yv), WW(tw), HH(e["size"] * PT_TO_SVG + 12))
            tf = b.text_frame; tf.word_wrap = False
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if e["anchor"] == "middle" else PP_ALIGN.LEFT
            r = p.add_run(); r.text = e["content"]
            style(r, e["size"], e["bold"], e["italic"], e["fill"])
        elif k == "math":
            tw = 500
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
                left, top, ww, hh = min(x1, x2), y1 - 1.5, max(2, abs(x2 - x1)), 3.0
            else:
                left, top, ww, hh = x1 - 1.5, min(y1, y2), 3.0, max(2, abs(y2 - y1))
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
    s.text(28, 30, "Fig. 1. Veritas — Pattern-aware reasoning for generalizable deepfake detection",
           size=17, bold=True)
    s.text(28, 52, "ICLR 2026 Oral  ·  forensics project redraw  ·  veritas-iclr × sample-card-iclr",
           size=11, fill="#666666")
    s.rect(1248, 14, 288, 38, "#FFFFFF", "#90A4AE", rx=8, dash=True)
    s.text(1264, 38, "🔥 train step   pattern tags", size=11, fill="#455A64")

    # ════ Stage 1 shell ════
    s.rect(20, 66, 1520, 372, "#FFFFFF", "#43A047", rx=14, sw=2.2)
    s.badge(36, 80, "1", "#2E7D32")
    s.text(92, 104, "Stage 1 · Pattern-Guided Cold-Start", size=15, bold=True, fill="#1B5E20")
    s.text(920, 104, "SFT pattern injection  →  MiPO reasoning alignment", size=12, fill="#558B2F")

    y = 126
    # Step1 D1
    s.rect(40, y, 236, 284, "#FFF8E1", "#A1887F", rx=10, dash=True, sw=1.6)
    s.text(158, y + 24, "Step 1 · D₁ SFT (36K)", size=12, bold=True, anchor="middle", fill="#5D4037")
    s.image("veritas_face_a.png", 58, y + 42, 58, 58, stroke="#8D6E63")
    s.image("veritas_face_b.png", 132, y + 42, 58, 58, stroke="#8D6E63")
    s.text(58, y + 120, "<fast> <planning>", size=11, fill="#5D4037")
    s.text(58, y + 144, "<reasoning> <conclusion>", size=11, fill="#5D4037")
    s.text(58, y + 168, "<reflection> <answer>", size=11, fill="#5D4037")
    s.rect(58, y + 196, 200, 64, "#FFFFFF", "#BCAAA4", rx=8)
    s.text(158, y + 222, "Semi-auto annotation", size=12, bold=True, anchor="middle", fill="#6D4C41")
    s.text(158, y + 246, "pattern templates", size=11, anchor="middle", fill="#8D6E63")

    s.line(276, y + 142, 300, y + 142)

    # Step2 Base + Pattern Injection + Initial Policy (compact column stack)
    s.rect(300, y, 210, 284, "#E8F5E9", "#66BB6A", rx=10, sw=1.6)
    s.text(405, y + 24, "Step 2 · Inject", size=12, bold=True, anchor="middle", fill="#1B5E20")
    s.image("01_base_robot.png", 350, y + 40, 110, 90)
    s.text(405, y + 148, "Base Model", size=13, bold=True, anchor="middle", fill="#2E7D32")
    s.rect(320, y + 164, 170, 44, "#C8E6C9", "#66A86A", rx=8)
    s.math(405, y + 182, [("L", False), ("1", True), ("  SFT 🔥", False)],
           size=13, anchor="middle", fill="#1B5E20")
    s.text(405, y + 210, "Pattern Injection", size=12, bold=True, anchor="middle", fill="#33691E")
    s.rect(320, y + 228, 170, 40, "#FFF3E0", "#FFB74D", rx=8)
    s.text(405, y + 254, "Initial Policy →", size=12, bold=True, anchor="middle", fill="#E65100")

    s.line(510, y + 142, 534, y + 142)

    # Step3 MiPO
    s.rect(534, y, 560, 284, "#FFEBEE", "#EF9A9A", rx=10, dash=True, sw=1.6)
    s.text(554, y + 24, "Step 3 · D₂ MiPO (3K) · Reasoning Alignment", size=12, bold=True, fill="#C62828")
    s.text(554, y + 48, "sample from Initial Policy  ·  mixed non-pref + human pref", size=11, fill="#8D6E63")

    # non-pref card — icon top, text below
    s.rect(552, y + 68, 252, 196, "#FFFFFF", "#E57373", rx=8)
    s.image("veritas_face_c.png", 568, y + 84, 52, 52, stroke="#E57373")
    s.text(640, y + 104, "✗ Non-preference", size=13, bold=True, fill="#C62828")
    s.text(640, y + 128, "inexact / vague", size=11, fill="#B71C1C")
    s.text(568, y + 156, "recitation-like reasoning", size=11, fill="#333333")
    s.text(568, y + 182, "sampled negatives", size=11, fill="#666666")
    s.text(568, y + 214, "down-weighted in MiPO", size=12, bold=True, fill="#C62828")
    s.text(568, y + 242, "s_w  (rejected)", size=11, fill="#8D6E63")

    # pref card
    s.rect(820, y + 68, 252, 196, "#FFFFFF", "#66BB6A", rx=8)
    s.image("veritas_face_a.png", 836, y + 84, 52, 52, stroke="#66BB6A")
    s.text(908, y + 104, "✓ Preference", size=13, bold=True, fill="#2E7D32")
    s.text(908, y + 128, "human annotated", size=11, fill="#1B5E20")
    s.text(836, y + 156, "precise & fine-grained", size=11, fill="#333333")
    s.text(836, y + 182, "e.g. iris / blending cue", size=11, fill="#555555")
    s.math(836, y + 214, [("L", False), ("2", True), ("  MiPO 🔥", False)], size=13, fill="#2E7D32")
    s.text(836, y + 242, "s_l  (chosen)", size=11, fill="#558B2F")

    s.line(1094, y + 142, 1118, y + 142)

    # Step4 Cold-started
    s.rect(1118, y, 400, 284, "#FFE0B2", "#EF6C00", rx=10, sw=2.0)
    s.text(1318, y + 28, "Step 4 · Cold-started Model", size=14, bold=True, anchor="middle", fill="#E65100")
    s.image("02_cold_robot.png", 1252, y + 52, 132, 120)
    s.text(1318, y + 196, "SFT + MiPO complete 🔥", size=13, bold=True, anchor="middle", fill="#BF360C")
    s.text(1318, y + 226, "reasoning foundation ready", size=12, anchor="middle", fill="#6D4C41")
    s.rect(1150, y + 244, 336, 28, "#FFF3E0", "#FFB74D", rx=8)
    s.text(1318, y + 263, "hand off  →  Stage 2 P-GRPO", size=12, bold=True, anchor="middle", fill="#E65100")

    # vertical connector Stage1→2
    s.line(780, 438, 780, 466, sw=2.4)

    # ════ Stage 2 ════
    s.rect(20, 466, 1520, 394, "#FFFFFF", "#7E57C2", rx=14, sw=2.2)
    s.badge(36, 480, "2", "#5E35B1")
    s.text(92, 504, "Stage 2 · Pattern-Aware Group Relative Policy Optimization (P-GRPO)",
           size=14, bold=True, fill="#4527A0")

    y2 = 526
    # Step5 D3
    s.rect(40, y2, 200, 304, "#E3F2FD", "#64B5F6", rx=10, dash=True)
    s.text(140, y2 + 26, "Step 5 · D₃", size=13, bold=True, anchor="middle", fill="#1565C0")
    s.text(140, y2 + 52, "P-GRPO set", size=12, bold=True, anchor="middle", fill="#0D47A1")
    s.image("veritas_face_b.png", 58, y2 + 72, 66, 66, stroke="#64B5F6")
    s.image("veritas_face_c.png", 140, y2 + 72, 66, 66, stroke="#64B5F6")
    s.text(140, y2 + 164, "Fake / Real", size=12, bold=True, anchor="middle", fill="#1565C0")
    s.text(140, y2 + 192, "~8–9K in-domain", size=11, anchor="middle", fill="#455A64")
    s.text(140, y2 + 220, "binary labels only", size=11, anchor="middle", fill="#546E7A")
    s.text(140, y2 + 252, "community extensible", size=11, anchor="middle", fill="#78909C")
    s.text(140, y2 + 284, "customize detector", size=11, bold=True, anchor="middle", fill="#1976D2")

    s.line(240, y2 + 152, 264, y2 + 152)

    # Step6 Online sampling
    s.rect(264, y2, 560, 304, "#EDE7F6", "#9575CD", rx=10, dash=True)
    s.text(284, y2 + 26, "Step 6 · Online sampling", size=13, bold=True, fill="#6A1B9A")
    s.math(560, y2 + 26, [("O", False), ("1", True), (" … ", False), ("O", False), ("G", True)],
           size=13, fill="#4A148C")
    s.text(284, y2 + 52, "Cold-started Model → group rollouts", size=11, fill="#7E57C2")

    samples = [
        ("veritas_face_a.png", "correct + plan", True, "1"),
        ("veritas_face_b.png", "wrong answer", False, "2"),
        ("veritas_face_c.png", "strong reflect", True, "3"),
    ]
    for i, (face, tag, ok, idx) in enumerate(samples):
        x = 284 + i * 172
        fill = "#E8F5E9" if ok else "#FFEBEE"
        stroke = "#66BB6A" if ok else "#EF9A9A"
        s.rect(x, y2 + 72, 160, 212, fill, stroke, rx=8)
        s.image(face, x + 14, y2 + 86, 48, 48, stroke=stroke)
        s.math(x + 76, y2 + 112, [("O", False), (idx, True)], size=14, fill="#222")
        s.text(x + 118, y2 + 112, "✓" if ok else "✗", size=15, bold=True,
               fill="#2E7D32" if ok else "#C62828")
        s.text(x + 14, y2 + 154, "<reasoning>", size=11, fill="#555")
        s.text(x + 14, y2 + 180, tag, size=12, bold=True, fill="#333")
        s.text(x + 14, y2 + 208, "<answer>…", size=11, fill="#555")
        s.math(x + 14, y2 + 240, [("R", False), (idx, True)], size=13, fill="#4527A0")
        s.text(x + 14, y2 + 268, "group score", size=11, fill="#78909C")

    s.line(824, y2 + 152, 848, y2 + 152)

    # Step7 Rewards
    s.rect(848, y2, 330, 304, "#E8F5E9", "#66BB6A", rx=10, dash=True, sw=1.8)
    s.image("04_reward.png", 972, y2 + 18, 72, 72)
    s.text(1013, y2 + 108, "Step 7 · Rewards", size=13, bold=True, anchor="middle", fill="#2E7D32")
    s.math(868, y2 + 140, [
        ("R", False), ("=", False), ("R", False), ("pat", True),
        ("+", False), ("R", False), ("ref", True),
        ("+", False), ("R", False), ("fmt", True),
    ], size=13, fill="#1B5E20")
    s.text(868, y2 + 174, "• Pattern: plan / reflect if correct", size=12, fill="#333")
    s.text(868, y2 + 202, "• Reflection: novelty measure", size=12, fill="#333")
    s.text(868, y2 + 230, "• Format: valid <tag> schema", size=12, fill="#333")
    s.rect(868, y2 + 252, 290, 36, "#C8E6C9", "#66A86A", rx=8)
    s.math(1013, y2 + 275, [("A", False), ("i", True), (" ← normalize R", False)],
           size=12, anchor="middle", fill="#1B5E20")

    s.line(1178, y2 + 152, 1202, y2 + 152)

    # Step8 Veritas
    s.rect(1202, y2, 316, 220, "#C8E6C9", "#43A047", rx=10, sw=2.2)
    s.text(1360, y2 + 28, "Step 8 · Veritas", size=15, bold=True, anchor="middle", fill="#1B5E20")
    s.image("03_veritas_robot.png", 1290, y2 + 44, 140, 120)
    s.math(1360, y2 + 184, [("L", False), ("3", True), ("  Pattern Incentivize", False)],
           size=12, anchor="middle", fill="#2E7D32")
    s.text(1360, y2 + 208, "P-GRPO policy 🔥", size=12, bold=True, anchor="middle", fill="#1B5E20")

    s.rect(1202, y2 + 236, 316, 68, "#FFFFFF", "#90A4AE", rx=10, dash=True)
    s.text(1360, y2 + 262, "detect + explain", size=13, bold=True, anchor="middle", fill="#37474F")
    s.text(1360, y2 + 288, "OOD-generalizable forensics", size=11, anchor="middle", fill="#607D8B")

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


if __name__ == "__main__":
    main()
