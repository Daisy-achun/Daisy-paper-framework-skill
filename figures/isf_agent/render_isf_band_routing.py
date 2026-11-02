#!/usr/bin/env python3
"""Band-Routing — Type A (GitHub Daisy skill @ Oct 31 ~22:00 palette).

Cream #FFF6E0 inference + peach Policy + blue Tools/SFT #EAF2FB + lavender GRPO #F0EAF8.
Arrows #4A6FA5. Matches user Band-Routing cream-panel reference.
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
W, H = 1560, 900
SLIDE_W_IN = 13.333
PT_TO_SVG = W / (SLIDE_W_IN * 72)

CREAM, CREAM_S = "#FFF6E0", "#E0D2B8"
PEACH, PEACH_S = "#F7D6C8", "#C48B6A"
BLUE, BLUE_S = "#EAF2FB", "#A8BFD4"
LAV, LAV_S = "#F0EAF8", "#D0C4E0"
PROC, PROC_S = "#D6E6F5", "#5B7A9D"
POS, POS_S = "#D8F0D8", "#5A9A5A"
ARROW = "#4A6FA5"
INK, MUTED = "#222222", "#555555"


def svg_pt(pt: float) -> float:
    return round(pt * PT_TO_SVG, 2)


def asset(name: str) -> Path | None:
    p = ICONS / name
    return p if p.exists() else None


def uri(name: str) -> str:
    return "data:image/png;base64," + base64.b64encode(asset(name).read_bytes()).decode()


def rgb(c: str) -> RGBColor:
    c = c.lstrip("#")
    return RGBColor(int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16))


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


class Scene:
    def __init__(self):
        self.els = []

    def rect(self, x, y, w, h, fill, stroke, rx=10, dash=False, sw=1.4):
        self.els.append(dict(kind="rect", x=x, y=y, w=w, h=h, fill=fill,
                             stroke=stroke, rx=rx, dash=dash, sw=sw))

    def text(self, x, y, s, size=12, bold=False, italic=False, fill=INK, anchor="start"):
        self.els.append(dict(kind="text", x=x, y=y, content=s, size=size,
                             bold=bold, italic=italic, fill=fill, anchor=anchor))

    def math(self, x, y, segs, size=12, bold=True, italic=True, fill=INK, anchor="start"):
        self.els.append(dict(kind="math", x=x, y=y, segs=segs, size=size,
                             bold=bold, italic=italic, fill=fill, anchor=anchor))

    def image(self, name, x, y, w, h, stroke=None):
        self.els.append(dict(kind="image", name=name, x=x, y=y, w=w, h=h, stroke=stroke))

    def line(self, x1, y1, x2, y2, sw=1.5, color=ARROW, arrow=True):
        self.els.append(dict(kind="line", x1=x1, y1=y1, x2=x2, y2=y2, sw=sw, color=color, arrow=arrow))

    def badge(self, x, y, label, fill):
        bw = 36 if len(str(label)) <= 1 else 44
        self.rect(x, y, bw, 34, fill, fill, rx=17, sw=0)
        self.text(x + bw / 2, y + 23, str(label), size=13, bold=True, fill="#FFFFFF", anchor="middle")


def to_svg(sc: Scene) -> str:
    parts = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        f'''  <defs>
    <marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M0 0 L10 5 L0 10 z" fill="{ARROW}"/>
    </marker>
    <filter id="sh"><feDropShadow dx="0" dy="1" stdDeviation="1.2" flood-opacity="0.07"/></filter>
    <style>.t{{font-family:Helvetica,Arial,sans-serif}}.tb{{font-weight:700}}.tm{{font-style:italic}}</style>
  </defs>''',
        f'  <rect width="{W}" height="{H}" fill="#FFFFFF"/>',
    ]
    for e in sc.els:
        k = e["kind"]
        if k == "rect":
            dash = ' stroke-dasharray="5 4"' if e["dash"] else ""
            filt = ' filter="url(#sh)"' if e["w"] > 200 else ""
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
            weight = "font-weight:700;" if e["bold"] else ""
            style = "font-style:italic;" if e["italic"] else ""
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
                    f'rx="4" fill="#FFF" stroke="{e["stroke"]}" stroke-width="1"/>'
                )
            parts.append(
                f'  <image href="{uri(e["name"])}" x="{e["x"]}" y="{e["y"]}" width="{e["w"]}" '
                f'height="{e["h"]}" preserveAspectRatio="xMidYMid meet"/>'
            )
        elif k == "line":
            mark = ' marker-end="url(#a)"' if e["arrow"] else ""
            parts.append(
                f'  <line x1="{e["x1"]}" y1="{e["y1"]}" x2="{e["x2"]}" y2="{e["y2"]}" '
                f'stroke="{e.get("color", ARROW)}" stroke-width="{e["sw"]}"{mark}/>'
            )
    parts.append("</svg>")
    return "\n".join(parts)


def export_svg_png(svg_text: str, stem: str):
    svg_p = OUT / f"{stem}.svg"
    png_p = OUT / f"{stem}.png"
    svg_p.write_text(svg_text, encoding="utf-8")
    html = OUT / "_qa.html"
    html.write_text(
        "<!DOCTYPE html><html><body style='margin:0;background:#fff'>"
        f"<img src='{svg_p.resolve().as_uri()}' width='{W*2}' height='{H*2}' style='display:block'/>"
        "</body></html>",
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

    def style(run, size, bold=False, italic=False, col=INK, is_sub=False):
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
            p = b.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if e["anchor"] == "middle" else PP_ALIGN.LEFT
            r = p.add_run(); r.text = e["content"]
            style(r, e["size"], e["bold"], e["italic"], e["fill"])
        elif k == "math":
            tw = 560
            xv = e["x"] - tw / 2 if e["anchor"] == "middle" else e["x"]
            yv = e["y"] - e["size"] * PT_TO_SVG - 1
            b = slide.shapes.add_textbox(X(xv), Y(yv), WW(tw), HH(e["size"] * PT_TO_SVG + 14))
            p = b.text_frame.paragraphs[0]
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
                left, top, ww, hh = min(x1, x2), y1 - 1.2, max(2, abs(x2 - x1)), 2.4
            else:
                left, top, ww, hh = x1 - 1.2, min(y1, y2), 2.4, max(2, abs(y2 - y1))
            sh = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, X(left), Y(top), WW(ww), HH(hh))
            sh.fill.solid(); sh.fill.fore_color.rgb = rgb(e.get("color", ARROW))
            sh.line.fill.background()

    if png_p and png_p.exists() and png_p.stat().st_size > 1000:
        proof = prs.slides.add_slide(prs.slide_layouts[6])
        proof.shapes.add_picture(str(png_p), Inches(0), Inches(0), Inches(13.333), Inches(7.5))

    pptx_p = OUT / f"{stem}_editable.pptx"
    prs.save(pptx_p)
    return pptx_p


def build() -> Scene:
    s = Scene()

    s.text(24, 30, "Fig. 1. Band-Routing Tool-Aware Forensics Agent (v2.0)", size=17, bold=True)
    s.text(24, 52, "Adaptive band router with tool-aware forensics", size=12, fill=MUTED)
    s.rect(1220, 14, 316, 38, "#FFFFFF", "#B0B0B0", rx=8, dash=True, sw=1)
    s.text(1236, 38, "🔥 Trainable/LoRA    ❄ Frozen tools", size=12, fill=MUTED)

    # (a) cream inference
    s.rect(18, 64, 1180, 520, CREAM, CREAM_S, rx=12, sw=1.5)
    s.badge(34, 78, "a", PEACH_S)
    s.text(88, 100, "Inference — Band-Routing Tool-Aware Agent", size=14, bold=True, fill="#5D4037")

    y = 120
    s.rect(36, y, 150, 160, "#FFFFFF", "#C0B090", rx=8)
    s.image("08_input.png", 52, y + 12, 118, 100)
    s.text(111, y + 132, "Input image", size=13, bold=True, anchor="middle")
    s.text(111, y + 152, "AIGC / photo", size=11, anchor="middle", fill=MUTED)

    s.line(186, y + 80, 208, y + 80)

    s.rect(208, y, 240, 160, "#FFFFFF", PROC_S, rx=8, dash=True)
    s.text(328, y + 24, "Band candidates", size=12, bold=True, anchor="middle", fill=PROC_S)
    s.image("09_semantic.png", 224, y + 40, 64, 64)
    s.image("10_forensic.png", 300, y + 40, 64, 64)
    s.rect(380, y + 48, 52, 26, POS, POS_S, rx=6)
    s.text(406, y + 66, "High", size=11, bold=True, anchor="middle", fill=POS_S)
    s.rect(380, y + 88, 52, 26, "#F5C6C8", "#C47A8A", rx=6)
    s.text(406, y + 106, "Low", size=11, bold=True, anchor="middle", fill="#C47A8A")

    s.line(448, y + 80, 470, y + 80)

    # peach Policy
    s.rect(470, y, 390, 160, PEACH, PEACH_S, rx=10, sw=1.8)
    s.image("01_router_robot.png", 486, y + 14, 64, 64)
    s.text(568, y + 28, "Policy Agent", size=14, bold=True, fill="#6A4030")
    s.text(568, y + 50, "Qwen2.5-VL + LoRA  🔥", size=12, fill=PEACH_S)
    s.rect(568, y + 64, 70, 26, PROC, PROC_S, rx=6)
    s.text(603, y + 82, "Route", size=12, bold=True, anchor="middle", fill=PROC_S)
    s.rect(648, y + 64, 86, 26, "#F5C6C8", "#C47A8A", rx=6)
    s.text(691, y + 82, "Call tool", size=12, bold=True, anchor="middle", fill="#C47A8A")
    s.rect(744, y + 64, 86, 26, "#FFF0C8", "#C9A227", rx=6)
    s.text(787, y + 82, "Observe", size=12, bold=True, anchor="middle", fill="#8A7020")
    s.text(568, y + 116, "Step A · band route", size=12, bold=True, fill="#6A4030")
    s.text(568, y + 140, "go_high  |  go_low  |  both", size=12, fill=MUTED)

    s.line(860, y + 80, 882, y + 80)

    s.rect(882, y, 296, 160, BLUE, BLUE_S, rx=8)
    s.text(1030, y + 28, "Answer · path log", size=13, bold=True, anchor="middle", fill=PROC_S)
    s.rect(898, y + 44, 264, 100, "#FFFFFF", BLUE_S, rx=6)
    s.text(1030, y + 76, '{"route":"go_low",', size=12, bold=True, anchor="middle", fill=PROC_S)
    s.text(1030, y + 100, '"tools":["T1","T3"],', size=12, bold=True, anchor="middle", fill=PROC_S)
    s.text(1030, y + 124, '"fake_score":0.81}', size=12, bold=True, anchor="middle", fill=PROC_S)

    # trajectories
    s.text(36, 308, "Example trajectories", size=13, bold=True, fill="#5D4037")

    s.rect(36, 326, 560, 236, "#FFFFFF", POS_S, rx=10)
    s.rect(50, 340, 168, 28, POS, POS_S, rx=6)
    s.text(134, 359, "GenImage · go_high", size=12, bold=True, anchor="middle", fill=POS_S)
    s.text(50, 392, "1  Route: high-semantic", size=12)
    s.text(50, 420, "2  Call: T2 / VLM", size=12, fill=MUTED)
    s.text(50, 448, "3  Observe: score_high", size=12, fill=MUTED)
    s.text(50, 482, "→ adopt (skip low expert)", size=13, bold=True, fill=POS_S)
    s.image("09_semantic.png", 420, 360, 150, 150, stroke=POS_S)

    s.rect(612, 326, 566, 236, "#FFFFFF", "#C47A8A", rx=10)
    s.rect(626, 340, 180, 28, "#F5C6C8", "#C47A8A", rx=6)
    s.text(716, 359, "Chameleon · go_low", size=12, bold=True, anchor="middle", fill="#C47A8A")
    s.text(626, 392, "1  Route: low / expert", size=12)
    s.text(626, 420, "2  Call: T1 · T3 ELA", size=12, fill=MUTED)
    s.text(626, 448, "3  Observe: score_low", size=12, fill=MUTED)
    s.text(626, 482, "→ beat pure expert_low", size=13, bold=True, fill="#C47A8A")
    s.image("10_forensic.png", 1000, 360, 150, 150, stroke="#C47A8A")

    # Tool Bank
    s.rect(1216, 64, 324, 520, BLUE, PROC_S, rx=12, sw=1.6)
    s.text(1378, 96, "Tool Bank  ❄", size=15, bold=True, anchor="middle", fill=PROC_S)
    s.text(1378, 120, "Frozen · external experts", size=12, anchor="middle", fill=MUTED)
    for i, (title, sub) in enumerate([
        ("T1 logistic", "score_low"),
        ("T2 high clues", "region brief"),
        ("T3 ELA / HP", "artifact map"),
        ("T4 re-query", "refresh bands"),
    ]):
        top = 148 + i * 88
        s.rect(1236, top, 284, 76, "#FFFFFF", BLUE_S, rx=8)
        s.text(1252, top + 30, title, size=13, bold=True, fill=PROC_S)
        s.text(1252, top + 54, sub, size=12, fill=MUTED)
        if title.startswith("T3"):
            s.image("10_forensic.png", 1428, top + 12, 72, 52, stroke=BLUE_S)
    s.rect(1236, 520, 284, 44, "#F5C6C8", "#C47A8A", rx=8)
    s.text(1378, 548, "Step B · call / fuse / reject", size=12, bold=True,
           anchor="middle", fill="#8A4050")

    s.line(780, 584, 780, 608, sw=2)

    # (b1) SFT blue
    s.rect(18, 608, 760, 272, BLUE, BLUE_S, rx=12, sw=1.5)
    s.badge(34, 622, "b1", PROC_S)
    s.text(92, 644, "Stage 1 · SFT (protocol)", size=14, bold=True, fill=PROC_S)

    s.rect(40, 668, 228, 70, POS, POS_S, rx=8)
    s.text(154, 696, "High-prefer", size=13, bold=True, anchor="middle", fill=POS_S)
    s.text(154, 720, "schema OK", size=12, anchor="middle", fill=MUTED)

    s.rect(284, 668, 228, 70, "#F5C6C8", "#C47A8A", rx=8)
    s.text(398, 696, "Low-prefer", size=13, bold=True, anchor="middle", fill="#C47A8A")
    s.text(398, 720, "schema OK", size=12, anchor="middle", fill=MUTED)

    s.rect(528, 668, 228, 70, "#FCE4EC", "#C47A8A", rx=8)
    s.text(642, 696, "Conflict (few)", size=13, bold=True, anchor="middle", fill="#C47A8A")
    s.text(642, 720, "reject → re-route", size=12, anchor="middle", fill=MUTED)

    s.rect(40, 760, 716, 100, "#FFFFFF", BLUE_S, rx=8)
    s.text(56, 796, "Route → Call → Observe → Answer", size=14, bold=True, fill=PROC_S)
    s.text(56, 826, "JSON schema · short LoRA SFT", size=12, fill=MUTED)
    s.text(56, 850, "freeze Tool Bank", size=12, fill=MUTED)

    # (b2) GRPO lavender
    s.rect(798, 608, 742, 272, LAV, LAV_S, rx=12, sw=1.5)
    s.badge(814, 622, "b2", "#7A6A8A")
    s.text(872, 644, "Stage 2 · GRPO", size=14, bold=True, fill="#5B4A6A")
    s.image("07_reward.png", 1460, 618, 54, 54)

    s.rect(820, 668, 130, 64, POS, POS_S, rx=8)
    s.math(885, 694, [("O", False), ("1", True), (" ✓", False)], size=13, bold=True,
           fill=POS_S, anchor="middle")
    s.text(885, 718, "go_low+T1", size=11, anchor="middle", fill=MUTED)

    s.rect(964, 668, 130, 64, "#FCE4EC", "#C47A8A", rx=8)
    s.math(1029, 694, [("O", False), ("2", True), (" ✗", False)], size=13, bold=True,
           fill="#C47A8A", anchor="middle")
    s.text(1029, 718, "wrong band", size=11, anchor="middle", fill=MUTED)

    s.rect(1108, 668, 140, 64, "#FCE4EC", "#C47A8A", rx=8)
    s.math(1178, 694, [("O", False), ("G", True), (" ✗", False)], size=13, bold=True,
           fill="#C47A8A", anchor="middle")
    s.text(1178, 718, "blind follow", size=11, anchor="middle", fill=MUTED)

    s.rect(820, 746, 700, 54, PEACH, PEACH_S, rx=8)
    s.math(1170, 778, [
        ("R", False), ("=α", False), ("R", False), ("task", True),
        ("+ρ", False), ("R", False), ("route", True),
        ("+γ", False), ("R", False), ("select", True),
        ("−λ", False), ("R", False), ("cost", True),
    ], size=13, anchor="middle", fill="#6A4030")

    s.rect(820, 810, 130, 40, "#FFFFFF", LAV_S, rx=7)
    s.math(885, 836, [("R", False), ("task", True)], size=11, anchor="middle", fill="#5B4A6A")
    s.rect(960, 810, 130, 40, "#FFFFFF", LAV_S, rx=7)
    s.math(1025, 836, [("R", False), ("route", True)], size=11, anchor="middle", fill="#5B4A6A")
    s.rect(1100, 810, 130, 40, "#FFFFFF", LAV_S, rx=7)
    s.math(1165, 836, [("R", False), ("select", True)], size=11, anchor="middle", fill="#5B4A6A")
    s.rect(1240, 810, 130, 40, "#FFFFFF", LAV_S, rx=7)
    s.math(1305, 836, [("R", False), ("cost", True)], size=11, anchor="middle", fill="#5B4A6A")

    s.rect(1380, 810, 140, 40, PEACH, PEACH_S, rx=7)
    s.text(1450, 836, "🔥 adopt / fuse", size=11, bold=True, anchor="middle", fill="#6A4030")

    return s


def main():
    sc = build()
    stem = "isf_band_routing_framework"
    svg = to_svg(sc)
    svg_p, png_p = export_svg_png(svg, stem)
    pptx_p = export_pptx(sc, stem, png_p if png_p.exists() else None)
    print("SVG", svg_p.stat().st_size)
    print("PNG", png_p.stat().st_size if png_p.exists() else 0)
    print("PPTX", pptx_p.stat().st_size)


if __name__ == "__main__":
    main()
