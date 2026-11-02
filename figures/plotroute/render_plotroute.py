#!/usr/bin/env python3
"""PlotRoute Fig.1 — confidence-gated scientific plot agent.

Style lock: compositions/atar-agent × looks/agent-panel
Same-source layout → SVG → PNG; layout → editable PPTX.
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
W, H = 1480, 820
SLIDE_W_IN = 13.333
PT_TO_SVG = W / (SLIDE_W_IN * 72)


def svg_pt(pt: float) -> float:
    return round(pt * PT_TO_SVG, 2)


def asset(name: str) -> Path | None:
    for base in (ICONS, CHIPS):
        p = base / name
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

    def line(self, x1, y1, x2, y2, sw=2.2, color="#455A64", arrow=True):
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
    <filter id="sh"><feDropShadow dx="0" dy="1" stdDeviation="1.1" flood-opacity="0.10"/></filter>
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
    html = OUT / "_qa_plotroute.html"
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
            tw = max(160, int(len(e["content"]) * e["size"] * 0.8 * PT_TO_SVG))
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

    # Title + legend
    s.text(28, 30, "Fig. 1. PlotRoute: Confidence-Gated Scientific Plot Agent", size=18, bold=True)
    s.text(28, 54, "(a) Inference · (b1) SFT · (b2) GRPO", size=13, fill="#666666")
    s.rect(1188, 16, 268, 36, "#FFFFFF", "#90A4AE", rx=8, dash=True)
    s.text(1204, 38, "🔥 LoRA   ❄ Tool Bank", size=12, fill="#455A64")

    # (a) Inference shell — cream
    s.rect(20, 68, 1440, 460, "#FFF8E1", "#E0C86A", rx=14, sw=1.8)
    s.text(40, 96, "(a) Inference — Adaptive Plot Router", size=15, bold=True, fill="#5D4037")

    # 1 Input
    s.rect(44, 120, 150, 170, "#FFFFFF", "#BCAAA4", rx=10)
    s.image("05_input.png", 63, 136, 112, 90, stroke="#BCAAA4")
    s.text(119, 250, "Figure x", size=14, bold=True, anchor="middle")
    s.text(119, 276, "① input + q", size=12, anchor="middle", fill="#666")

    s.line(194, 205, 220, 205)

    # 2 Uncertainty probe
    s.rect(220, 120, 180, 170, "#FFFFFF", "#64B5F6", rx=10)
    s.image("06_uncertainty.png", 268, 136, 84, 84)
    s.math(310, 240, [("u", False), ("x", True)], size=14, bold=True, italic=True,
           fill="#1565C0", anchor="middle")
    s.text(310, 266, "② probe", size=12, anchor="middle", fill="#666")

    s.line(400, 205, 426, 205)

    # 3 Policy hero (peach)
    s.rect(426, 120, 280, 170, "#FFE0B2", "#EF6C00", rx=10, sw=2.0)
    s.image("01_policy_robot.png", 446, 136, 72, 72)
    s.text(560, 156, "Policy Agent 🔥", size=14, bold=True, fill="#BF360C")
    s.text(516, 188, "Qwen2.5-VL + LoRA", size=12, fill="#E65100")
    s.text(516, 220, "Step A · go_easy / go_plot / go_caption", size=12, bold=True, fill="#BF360C")
    s.text(516, 248, "how hard is this figure?", size=12, fill="#6D4C41")
    s.text(566, 276, "③ route", size=12, anchor="middle", fill="#8D6E63")

    s.line(566, 290, 566, 318, color="#EF6C00")
    s.line(566, 318, 760, 318, color="#EF6C00")
    s.text(620, 308, "if go_plot / go_caption", size=12, bold=True, fill="#E65100")

    s.line(706, 205, 732, 205)

    # 4 Trajectories
    s.rect(732, 120, 420, 170, "#FFFFFF", "#A1887F", rx=10)
    s.text(742, 144, "④ Example paths", size=13, bold=True, fill="#5D4037")

    s.rect(748, 160, 124, 110, "#E8F5E9", "#66BB6A", rx=8)
    s.text(810, 186, "go_easy", size=13, bold=True, anchor="middle", fill="#2E7D32")
    s.math(810, 214, [("low ", False), ("u", False), ("x", True)], size=12, bold=False,
           italic=True, fill="#333", anchor="middle")
    s.text(810, 240, "VLM only", size=12, anchor="middle", fill="#555")
    s.text(810, 262, "no tools", size=12, bold=True, anchor="middle", fill="#1B5E20")

    s.rect(880, 160, 124, 110, "#FFF3E0", "#FFB74D", rx=8)
    s.text(942, 186, "go_plot", size=13, bold=True, anchor="middle", fill="#E65100")
    s.math(942, 214, [("mid ", False), ("u", False), ("x", True)], size=12, bold=False,
           italic=True, fill="#333", anchor="middle")
    s.text(942, 240, "call T1/T2", size=12, bold=True, anchor="middle", fill="#BF360C")
    s.text(942, 262, "↓ Tool Bank", size=12, bold=True, anchor="middle", fill="#E65100")

    s.rect(1012, 160, 124, 110, "#E0F2F1", "#26A69A", rx=8)
    s.text(1074, 186, "go_caption", size=12, bold=True, anchor="middle", fill="#00695C")
    s.math(1074, 214, [("high ", False), ("u", False), ("x", True)], size=12, bold=False,
           italic=True, fill="#333", anchor="middle")
    s.text(1074, 240, "OCR + fuse", size=12, bold=True, anchor="middle", fill="#00796B")
    s.text(1074, 262, "then answer", size=12, anchor="middle", fill="#555")

    s.line(942, 270, 942, 318, color="#EF6C00")
    s.line(942, 318, 1180, 318, color="#EF6C00")

    # 5 Decision
    s.rect(1172, 120, 260, 170, "#E3F2FD", "#1976D2", rx=10)
    s.text(1302, 156, "⑤ Answer", size=14, bold=True, anchor="middle", fill="#0D47A1")
    s.text(1302, 188, '{"route":"go_plot",', size=12, bold=True, anchor="middle", fill="#1565C0")
    s.text(1302, 214, '"tools":["T1"],', size=12, bold=True, anchor="middle", fill="#1565C0")
    s.text(1302, 240, '"value":0.73}', size=12, bold=True, anchor="middle", fill="#1565C0")
    s.text(1302, 268, "JSON · path log", size=12, anchor="middle", fill="#455A64")

    # Tool Bank inline
    s.rect(220, 330, 960, 172, "#E3F2FD", "#1976D2", rx=12, sw=1.8)
    s.text(240, 358, "Step B · Tool Bank ❄  — only when go_plot / go_caption / call_tool",
           size=14, bold=True, fill="#0D47A1")

    tools = [
        (248, "02_chart.png", "T1", "ChartDigitize"),
        (468, "03_table.png", "T2", "TableExtract"),
        (688, "05_ocr.png", "T3", "OCR"),
        (908, "06_uncertainty.png", "T4", "Re-ask"),
    ]
    for x, icon, t, name in tools:
        s.rect(x, 380, 200, 96, "#FFFFFF", "#64B5F6", rx=10)
        s.image(icon, x + 14, 398, 52, 52)
        s.text(x + 126, 420, t, size=15, bold=True, anchor="middle", fill="#0D47A1")
        s.text(x + 126, 450, name, size=12, anchor="middle", fill="#455A64")

    s.rect(1188, 380, 244, 96, "#FFF59D", "#F9A825", rx=10)
    s.text(1310, 416, "call / fuse / abstain", size=14, bold=True, anchor="middle", fill="#F57F17")
    s.text(1310, 450, "then → Answer", size=13, bold=True, anchor="middle", fill="#5D4037")

    s.line(1302, 290, 1302, 380, color="#1976D2")

    s.line(740, 528, 740, 552, sw=2.4)

    # (b1) SFT
    s.rect(20, 552, 710, 248, "#E3F2FD", "#64B5F6", rx=14, sw=1.6)
    s.text(40, 584, "(b1) Stage 1 · SFT (protocol)", size=15, bold=True, fill="#0D47A1")
    s.rect(48, 610, 200, 80, "#C8E6C9", "#66BB6A", rx=10)
    s.text(148, 644, "easy → go_easy", size=14, bold=True, anchor="middle", fill="#1B5E20")
    s.text(148, 672, "schema OK", size=12, anchor="middle", fill="#2E7D32")
    s.rect(268, 610, 200, 80, "#FFE0B2", "#FFB74D", rx=10)
    s.text(368, 644, "numeric → go_plot", size=13, bold=True, anchor="middle", fill="#E65100")
    s.text(368, 672, "schema OK", size=12, anchor="middle", fill="#EF6C00")
    s.rect(488, 610, 210, 80, "#FFCDD2", "#EF9A9A", rx=10)
    s.text(593, 644, "tool spam → reject", size=13, bold=True, anchor="middle", fill="#C62828")
    s.text(593, 672, "no blind call", size=12, anchor="middle", fill="#E57373")
    s.rect(48, 710, 650, 66, "#FFFFFF", "#90CAF9", rx=10)
    s.text(373, 738, "Route → Call → Observe → Answer", size=15, bold=True, anchor="middle", fill="#1565C0")
    s.text(373, 764, "JSON schema · short LoRA SFT · freeze tools", size=12, anchor="middle", fill="#455A64")

    # (b2) GRPO
    s.rect(750, 552, 710, 248, "#EDE7F6", "#9575CD", rx=14, sw=1.6)
    s.text(770, 584, "(b2) Stage 2 · GRPO", size=15, bold=True, fill="#6A1B9A")
    s.image("04_reward.png", 1380, 568, 56, 56)

    s.rect(770, 610, 130, 70, "#E8F5E9", "#66BB6A", rx=8)
    s.math(835, 640, [("O", False), ("1", True), (" ✓", False)], size=14, bold=True,
           fill="#2E7D32", anchor="middle")
    s.text(835, 666, "go_plot+T1", size=12, anchor="middle", fill="#555")
    s.rect(916, 610, 130, 70, "#FFEBEE", "#EF9A9A", rx=8)
    s.math(981, 640, [("O", False), ("2", True), (" ✗", False)], size=14, bold=True,
           fill="#C62828", anchor="middle")
    s.text(981, 666, "wrong depth", size=12, anchor="middle", fill="#555")
    s.rect(1062, 610, 130, 70, "#FFEBEE", "#EF9A9A", rx=8)
    s.math(1127, 640, [("O", False), ("G", True), (" ✗", False)], size=14, bold=True,
           fill="#C62828", anchor="middle")
    s.text(1127, 666, "tool spam", size=12, anchor="middle", fill="#555")

    s.rect(1210, 610, 220, 70, "#FFFFFF", "#B39DDB", rx=8)
    s.math(1320, 640, [("R", False), ("acc", True), ("·", False), ("R", False), ("route", True)],
           size=13, anchor="middle", fill="#4A148C")
    s.math(1320, 666, [("R", False), ("select", True), ("·", False), ("R", False), ("cost", True)],
           size=13, anchor="middle", fill="#4A148C")

    s.rect(770, 700, 660, 76, "#FFE0B2", "#EF6C00", rx=10)
    s.math(1100, 732, [
        ("R", False), ("=α", False), ("R", False), ("acc", True),
        ("+ρ", False), ("R", False), ("route", True),
        ("+γ", False), ("R", False), ("select", True),
        ("−λ", False), ("R", False), ("cost", True),
    ], size=14, anchor="middle", fill="#BF360C")
    s.text(1100, 762, "GRPO · α≫ρ, γ>λ · route → select → answer", size=13, bold=True,
           anchor="middle", fill="#E65100")

    return s


def main():
    sc = build()
    stem = "plotroute_framework"
    svg = to_svg(sc)
    svg_p, png_p = export_svg_png(svg, stem)
    pptx_p = export_pptx(sc, stem, png_p if png_p.exists() else None)
    print("SVG", svg_p, svg_p.stat().st_size)
    print("PNG", png_p, png_p.stat().st_size if png_p.exists() else 0)
    print("PPTX", pptx_p, pptx_p.stat().st_size)


if __name__ == "__main__":
    main()
