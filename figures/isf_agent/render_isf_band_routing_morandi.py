#!/usr/bin/env python3
"""Band-Routing Fig — morandi-pipeline (AI绘图指令.docx palette).

network-rail × morandi-pipeline: white canvas, periwinkle #D0E0F0 blocks,
peach #FAD7C5 special ops, mint/gray rails, thin black Manhattan arrows,
dashed zoom for Tool Bank. NOT cream agent-panel.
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

# Morandi from AI绘图指令.docx
PERI = "#D0E0F0"
PERI_S = "#90A4C0"
PEACH = "#FAD7C5"
PEACH_S = "#E0A888"
MINT = "#E8F5E9"
MINT_S = "#A5D6A7"
GRAY = "#F5F5F5"
GRAY_S = "#B0BEC5"
INK = "#212121"
SOFT = "#455A64"


def svg_pt(pt: float) -> float:
    return round(pt * PT_TO_SVG, 2)


def asset(name: str) -> Path | None:
    p = ICONS / name
    return p if p.exists() else None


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

    def rect(self, x, y, w, h, fill, stroke, rx=8, dash=False, sw=1.25):
        self.els.append(dict(kind="rect", x=x, y=y, w=w, h=h, fill=fill,
                             stroke=stroke, rx=rx, dash=dash, sw=sw))

    def text(self, x, y, s, size=12, bold=False, italic=False, fill=INK,
             anchor="start"):
        self.els.append(dict(kind="text", x=x, y=y, content=s, size=size,
                             bold=bold, italic=italic, fill=fill, anchor=anchor))

    def math(self, x, y, segs, size=12, bold=True, italic=True, fill=INK,
             anchor="start"):
        self.els.append(dict(kind="math", x=x, y=y, segs=segs, size=size,
                             bold=bold, italic=italic, fill=fill, anchor=anchor))

    def image(self, name, x, y, w, h, stroke=None):
        self.els.append(dict(kind="image", name=name, x=x, y=y, w=w, h=h,
                             stroke=stroke))

    def line(self, x1, y1, x2, y2, sw=1.4, color=INK, arrow=True):
        self.els.append(dict(kind="line", x1=x1, y1=y1, x2=x2, y2=y2,
                             sw=sw, color=color, arrow=arrow))

    def circle(self, cx, cy, r, label, fill=GRAY, stroke=GRAY_S):
        self.els.append(dict(kind="circle", cx=cx, cy=cy, r=r, fill=fill,
                             stroke=stroke, label=label))


def to_svg(sc: Scene) -> str:
    parts = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        '''  <defs>
    <marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M0 0 L10 5 L0 10 z" fill="#212121"/>
    </marker>
    <style>.t{font-family:Helvetica,Arial,sans-serif}.tb{font-weight:700}.tm{font-style:italic}</style>
  </defs>''',
        f'  <rect width="{W}" height="{H}" fill="#FFFFFF"/>',
    ]
    for e in sc.els:
        k = e["kind"]
        if k == "rect":
            dash = ' stroke-dasharray="5 4"' if e["dash"] else ""
            parts.append(
                f'  <rect x="{e["x"]}" y="{e["y"]}" width="{e["w"]}" height="{e["h"]}" '
                f'rx="{e["rx"]}" fill="{e["fill"]}" stroke="{e["stroke"]}" '
                f'stroke-width="{e["sw"]}"{dash}/>'
            )
        elif k == "circle":
            parts.append(
                f'  <circle cx="{e["cx"]}" cy="{e["cy"]}" r="{e["r"]}" '
                f'fill="{e["fill"]}" stroke="{e["stroke"]}" stroke-width="1.2"/>'
            )
            parts.append(
                f'  <text x="{e["cx"]}" y="{e["cy"] + 5}" class="t tb" font-size="{svg_pt(14)}" '
                f'fill="{INK}" text-anchor="middle">{esc(e["label"])}</text>'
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
                f'stroke="{e.get("color", INK)}" stroke-width="{e["sw"]}"{mark}/>'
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
                sh.adjustments[0] = 0.08
            except Exception:
                pass
            if e["dash"]:
                ln = sh._element.spPr.find(qn("a:ln"))
                if ln is None:
                    ln = etree.SubElement(sh._element.spPr, qn("a:ln"))
                etree.SubElement(ln, qn("a:prstDash")).set("val", "dash")
        elif k == "circle":
            sh = slide.shapes.add_shape(
                MSO_SHAPE.OVAL, X(e["cx"] - e["r"]), Y(e["cy"] - e["r"]),
                WW(2 * e["r"]), HH(2 * e["r"])
            )
            sh.fill.solid(); sh.fill.fore_color.rgb = rgb(e["fill"])
            sh.line.color.rgb = rgb(e["stroke"])
            # label via textbox
            b = slide.shapes.add_textbox(
                X(e["cx"] - 12), Y(e["cy"] - 10), WW(24), HH(20)
            )
            p = b.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER
            r = p.add_run(); r.text = e["label"]
            style(r, 12, True, False, INK)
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
            tw = 560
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
                left, top, ww, hh = min(x1, x2), y1 - 1.2, max(2, abs(x2 - x1)), 2.4
            else:
                left, top, ww, hh = x1 - 1.2, min(y1, y2), 2.4, max(2, abs(y2 - y1))
            sh = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, X(left), Y(top), WW(ww), HH(hh))
            sh.fill.solid(); sh.fill.fore_color.rgb = rgb(e.get("color", INK))
            sh.line.fill.background()

    if png_p and png_p.exists() and png_p.stat().st_size > 1000:
        proof = prs.slides.add_slide(prs.slide_layouts[6])
        proof.shapes.add_picture(str(png_p), Inches(0), Inches(0), Inches(13.333), Inches(7.5))

    pptx_p = OUT / f"{stem}_editable.pptx"
    prs.save(pptx_p)
    return pptx_p


def build() -> Scene:
    s = Scene()

    s.text(28, 32, "Fig. 1. Band-Routing Tool-Aware Forensics Agent", size=17, bold=True)
    s.text(28, 54, "Input → Band priors → Policy route → Execute / Tools → Decision   ·   SFT → GRPO",
           size=12, fill=SOFT)

    # legend
    s.rect(1180, 16, 56, 22, PERI, PERI_S, rx=4)
    s.text(1244, 32, "process", size=11, fill=SOFT)
    s.rect(1320, 16, 56, 22, PEACH, PEACH_S, rx=4)
    s.text(1384, 32, "special", size=11, fill=SOFT)
    s.rect(1450, 16, 56, 22, MINT, MINT_S, rx=4)
    s.text(1514, 32, "data", size=11, fill=SOFT)

    y = 90
    # ── Main L→R pipeline ──
    # Input
    s.rect(40, y, 150, 150, MINT, MINT_S, rx=8)
    s.image("08_input.png", 58, y + 18, 114, 90)
    s.text(115, y + 128, "Input x", size=13, bold=True, anchor="middle")
    s.text(115, y + 146, "image", size=11, anchor="middle", fill=SOFT)

    s.line(190, y + 75, 220, y + 75)

    # Band priors (backbone-ish)
    s.rect(220, y, 210, 150, PERI, PERI_S, rx=8)
    s.text(325, y + 28, "Band priors", size=13, bold=True, anchor="middle")
    s.image("09_semantic.png", 236, y + 44, 54, 54)
    s.image("10_forensic.png", 300, y + 44, 54, 54)
    s.text(236, y + 114, "G(x) High", size=11, fill=SOFT)
    s.text(300, y + 114, "D(x) Low", size=11, fill=SOFT)
    s.text(325, y + 140, "candidates", size=11, anchor="middle", fill=SOFT)

    s.line(430, y + 75, 460, y + 75)

    # Policy — peach special
    s.rect(460, y, 240, 150, PEACH, PEACH_S, rx=8)
    s.image("01_router_robot.png", 476, y + 20, 56, 56)
    s.text(580, y + 36, "Policy", size=14, bold=True, fill=INK)
    s.text(548, y + 70, "Qwen2.5-VL+LoRA", size=11, fill=SOFT)
    s.text(548, y + 96, "go_high | go_low", size=12, bold=True)
    s.text(548, y + 120, "go_both", size=12, bold=True)
    s.text(580, y + 142, "band route", size=11, anchor="middle", fill=SOFT)

    s.line(700, y + 75, 730, y + 75)

    # Execute paths
    s.rect(730, y, 280, 150, PERI, PERI_S, rx=8)
    s.text(870, y + 28, "Execute path", size=13, bold=True, anchor="middle")
    s.rect(748, y + 48, 74, 78, MINT, MINT_S, rx=6)
    s.text(785, y + 78, "HIGH", size=12, bold=True, anchor="middle")
    s.text(785, y + 102, "VLM", size=11, anchor="middle", fill=SOFT)
    s.rect(832, y + 48, 74, 78, PEACH, PEACH_S, rx=6)
    s.text(869, y + 78, "LOW", size=12, bold=True, anchor="middle")
    s.text(869, y + 102, "tools", size=11, anchor="middle", fill=SOFT)
    s.rect(916, y + 48, 74, 78, GRAY, GRAY_S, rx=6)
    s.text(953, y + 78, "BOTH", size=12, bold=True, anchor="middle")
    s.text(953, y + 102, "fuse", size=11, anchor="middle", fill=SOFT)

    s.line(1010, y + 75, 1040, y + 75)

    # Decision
    s.rect(1040, y, 160, 150, PERI, PERI_S, rx=8)
    s.text(1120, y + 60, "Decision", size=13, bold=True, anchor="middle")
    s.text(1120, y + 90, "fake_score", size=12, anchor="middle", fill=SOFT)
    s.text(1120, y + 116, "+ path log", size=11, anchor="middle", fill=SOFT)

    # dashed zoom leader to Tool Bank
    s.line(869, y + 150, 869, 280, arrow=False, color=GRAY_S, sw=1.2)
    s.line(869, 280, 1240, 280, arrow=False, color=GRAY_S, sw=1.2)

    # ── Tool Bank exploded dashed box ──
    s.rect(1220, 90, 310, 320, "#FFFFFF", PERI_S, rx=8, dash=True, sw=1.5)
    s.text(1375, 118, "Tool Bank (zoom)", size=13, bold=True, anchor="middle", fill=SOFT)
    s.text(1375, 140, "❄ external · frozen", size=11, anchor="middle", fill=SOFT)
    for i, (title, sub) in enumerate([
        ("T1 logistic", "score_low"),
        ("T2 high clues", "region brief"),
        ("T3 ELA / HP", "artifact map"),
        ("T4 re-query", "refresh bands"),
    ]):
        top = 160 + i * 58
        s.rect(1240, top, 270, 48, PERI, PERI_S, rx=6)
        s.text(1256, top + 20, title, size=12, bold=True)
        s.text(1256, top + 40, sub, size=11, fill=SOFT)

    # ── Stage strip SFT | GRPO under pipeline ──
    s.rect(40, 300, 1140, 8, GRAY, GRAY_S, rx=2, sw=0.5)  # thin rail

    # Example path cards (flat)
    s.text(40, 340, "Example routes", size=13, bold=True)
    s.rect(40, 356, 360, 120, MINT, MINT_S, rx=8)
    s.text(56, 384, "GenImage → go_high", size=13, bold=True)
    s.text(56, 412, "1 High-K  2 VLM  3 score_high", size=12, fill=SOFT)
    s.text(56, 440, "skip low expert", size=12, fill=SOFT)

    s.rect(420, 356, 360, 120, PEACH, PEACH_S, rx=8)
    s.text(436, 384, "Chameleon → go_low", size=13, bold=True)
    s.text(436, 412, "1 Low-K  2 T1+T3  3 score_low", size=12, fill=SOFT)
    s.text(436, 440, "beat pure expert_low", size=12, fill=SOFT)

    s.rect(800, 356, 380, 120, PERI, PERI_S, rx=8)
    s.text(816, 384, "Conflict → go_both / reject", size=13, bold=True)
    s.text(816, 412, "fuse High+Low or reject flip", size=12, fill=SOFT)
    s.text(816, 440, "JSON path log", size=12, fill=SOFT)

    # Training panels — still flat Morandi, not cream agent footers
    s.rect(40, 510, 720, 350, "#FFFFFF", GRAY_S, rx=8, dash=True, sw=1.4)
    s.text(56, 542, "(b1) Stage 1 · Protocol SFT", size=14, bold=True)
    s.rect(56, 568, 200, 70, PERI, PERI_S, rx=6)
    s.text(156, 598, "High-prefer", size=12, bold=True, anchor="middle")
    s.text(156, 622, "schema OK", size=11, anchor="middle", fill=SOFT)
    s.rect(276, 568, 200, 70, PEACH, PEACH_S, rx=6)
    s.text(376, 598, "Low-prefer", size=12, bold=True, anchor="middle")
    s.text(376, 622, "schema OK", size=11, anchor="middle", fill=SOFT)
    s.rect(496, 568, 200, 70, GRAY, GRAY_S, rx=6)
    s.text(596, 598, "Conflict (few)", size=12, bold=True, anchor="middle")
    s.text(596, 622, "reject → re-route", size=11, anchor="middle", fill=SOFT)

    s.rect(56, 660, 680, 80, MINT, MINT_S, rx=6)
    s.text(72, 698, "Route → Call → Observe → Answer", size=13, bold=True)
    s.text(72, 726, "JSON schema · LoRA on Policy · freeze tools", size=12, fill=SOFT)

    s.circle(400, 790, 18, "+")
    s.text(430, 796, "LoRA adapters only (backbone frozen)", size=12, fill=SOFT)

    s.rect(800, 510, 730, 350, "#FFFFFF", GRAY_S, rx=8, dash=True, sw=1.4)
    s.text(816, 542, "(b2) Stage 2 · Band-Routing GRPO", size=14, bold=True)
    s.rect(816, 568, 140, 64, MINT, MINT_S, rx=6)
    s.math(886, 596, [("O", False), ("1", True), (" ✓", False)], size=13, anchor="middle")
    s.text(886, 620, "go_low+T1", size=11, anchor="middle", fill=SOFT)
    s.rect(972, 568, 140, 64, PEACH, PEACH_S, rx=6)
    s.math(1042, 596, [("O", False), ("2", True), (" ✗", False)], size=13, anchor="middle")
    s.text(1042, 620, "wrong band", size=11, anchor="middle", fill=SOFT)
    s.rect(1128, 568, 140, 64, PEACH, PEACH_S, rx=6)
    s.math(1198, 596, [("O", False), ("G", True), (" ✗", False)], size=13, anchor="middle")
    s.text(1198, 620, "blind follow", size=11, anchor="middle", fill=SOFT)

    s.rect(816, 656, 690, 70, PERI, PERI_S, rx=6)
    s.math(1160, 698, [
        ("R", False), ("=α", False), ("R", False), ("task", True),
        ("+ρ", False), ("R", False), ("route", True),
        ("+γ", False), ("R", False), ("select", True),
        ("−λ", False), ("R", False), ("cost", True),
    ], size=13, anchor="middle")

    s.rect(816, 750, 150, 48, GRAY, GRAY_S, rx=6)
    s.math(891, 780, [("R", False), ("task", True)], size=12, anchor="middle")
    s.rect(986, 750, 150, 48, GRAY, GRAY_S, rx=6)
    s.math(1061, 780, [("R", False), ("route", True)], size=12, anchor="middle")
    s.rect(1156, 750, 150, 48, GRAY, GRAY_S, rx=6)
    s.math(1231, 780, [("R", False), ("select", True)], size=12, anchor="middle")
    s.rect(1326, 750, 160, 48, GRAY, GRAY_S, rx=6)
    s.math(1406, 780, [("R", False), ("cost", True)], size=12, anchor="middle")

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
