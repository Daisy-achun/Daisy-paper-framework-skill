#!/usr/bin/env python3
"""PlotRoute Fig.1 — dense ATAR agent-panel grammar matching user Band-Routing ref.

Style lock: compositions/atar-agent × looks/agent-panel
NOT the sparse RoT L→R strip — cream shell + right Tool Bank float +
numbered trajectory cards + Route/Call/Observe chips + twin SFT/GRPO footers.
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
W, H = 1560, 900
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

    def line(self, x1, y1, x2, y2, sw=2.0, color="#455A64", arrow=True):
        self.els.append(dict(kind="line", x1=x1, y1=y1, x2=x2, y2=y2,
                             sw=sw, color=color, arrow=arrow))

    def badge(self, x, y, label, fill):
        bw = 36 if len(str(label)) <= 1 else 50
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
    <filter id="sh"><feDropShadow dx="0" dy="1.2" stdDeviation="1.3" flood-opacity="0.12"/></filter>
    <style>.t{font-family:Helvetica,Arial,sans-serif}.tb{font-weight:700}.tm{font-style:italic}</style>
  </defs>''',
        f'  <rect width="{W}" height="{H}" fill="#FFFFFF"/>',
    ]
    for e in sc.els:
        k = e["kind"]
        if k == "rect":
            dash = ' stroke-dasharray="7 4"' if e["dash"] else ""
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
    html = OUT / f"_qa_{stem}.html"
    html.write_text(
        "<!DOCTYPE html><html><body style='margin:0;background:#fff'>"
        f"<img src='{svg_p.resolve().as_uri()}' width='{W*2}' height='{H*2}' "
        "style='display:block'/></body></html>",
        encoding="utf-8",
    )
    return svg_p, png_p, html


def rasterize(html: Path, png_p: Path):
    chrome = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    subprocess.run(
        [chrome, "--headless=new", "--disable-gpu", "--no-sandbox",
         f"--screenshot={png_p}", f"--window-size={W*2},{H*2}",
         html.resolve().as_uri()],
        check=False, capture_output=True,
    )
    html.unlink(missing_ok=True)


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
            tw = 620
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
    """Dense grammar: cream inference + right Tool Bank + twin training footers."""
    s = Scene()

    s.text(24, 30, "Fig. 1. PlotRoute: Confidence-Gated Scientific Plot Agent", size=17, bold=True)
    s.text(24, 52, "(a) Inference · (b1) SFT · (b2) GRPO   ·   atar-agent × agent-panel",
           size=12, fill="#666666")
    s.rect(1240, 14, 296, 38, "#FFFFFF", "#90A4AE", rx=8, dash=True)
    s.text(1256, 38, "🔥 LoRA policy   ❄ frozen tools", size=12, fill="#455A64")

    # ════ (a) cream inference shell (left of Tool Bank) ════
    s.rect(18, 64, 1188, 520, "#FFF8E1", "#E0C86A", rx=14, sw=1.8)
    s.badge(34, 78, "a", "#F9A825")
    s.text(90, 100, "Inference — Adaptive Plot-Routing Tool-Aware Agent",
           size=14, bold=True, fill="#5D4037")

    y = 122
    # Input
    s.rect(36, y, 150, 168, "#FFFFFF", "#BCAAA4", rx=10)
    s.image("05_input.png", 52, y + 14, 118, 100, stroke="#BCAAA4")
    s.text(111, y + 134, "Figure x + q", size=13, bold=True, anchor="middle", fill="#5D4037")
    s.text(111, y + 156, "paper plot crop", size=11, anchor="middle", fill="#795548")

    s.line(186, y + 84, 208, y + 84)

    # Modality candidates (like High/Low bands)
    s.rect(208, y, 250, 168, "#FFFFFF", "#64B5F6", rx=10, dash=True)
    s.text(333, y + 24, "Modality candidates", size=12, bold=True, anchor="middle", fill="#1565C0")
    s.image("02_chart.png", 224, y + 42, 70, 70)
    s.image("03_table.png", 306, y + 42, 70, 70)
    s.rect(390, y + 48, 54, 26, "#BBDEFB", "#1976D2", rx=8)
    s.text(417, y + 66, "chart", size=11, bold=True, anchor="middle", fill="#0D47A1")
    s.rect(390, y + 88, 54, 26, "#E1BEE7", "#8E24AA", rx=8)
    s.text(417, y + 106, "table", size=11, bold=True, anchor="middle", fill="#6A1B9A")
    s.math(333, y + 140, [("u", False), ("x", True), (" probe", False)],
           size=12, bold=True, fill="#1565C0", anchor="middle")
    s.text(333, y + 160, "not forced yet", size=11, anchor="middle", fill="#78909C")

    s.line(458, y + 84, 480, y + 84)

    # Policy Agent — peach hero with Route / Call / Observe
    s.rect(480, y, 380, 168, "#FFE0B2", "#EF6C00", rx=10, sw=2.0)
    s.image("01_policy_robot.png", 496, y + 16, 68, 68)
    s.text(580, y + 28, "Policy Agent 🔥", size=14, bold=True, fill="#BF360C")
    s.text(580, y + 52, "Qwen2.5-VL + LoRA", size=12, fill="#E65100")
    # action chips
    s.rect(580, y + 68, 72, 28, "#BBDEFB", "#1976D2", rx=8)
    s.text(616, y + 87, "Route", size=12, bold=True, anchor="middle", fill="#0D47A1")
    s.rect(660, y + 68, 88, 28, "#F8BBD0", "#EC407A", rx=8)
    s.text(704, y + 87, "Call tool", size=12, bold=True, anchor="middle", fill="#AD1457")
    s.rect(756, y + 68, 86, 28, "#FFF59D", "#F9A825", rx=8)
    s.text(799, y + 87, "Observe", size=12, bold=True, anchor="middle", fill="#F57F17")
    s.text(580, y + 118, "Step A · go_easy | go_plot | go_caption", size=12, bold=True, fill="#BF360C")
    s.text(580, y + 144, "how hard is this figure?  where is evidence?", size=11, fill="#6D4C41")

    s.line(860, y + 84, 882, y + 84)

    # Answer JSON
    s.rect(882, y, 302, 168, "#E3F2FD", "#1976D2", rx=10)
    s.text(1033, y + 28, "Answer · path log", size=13, bold=True, anchor="middle", fill="#0D47A1")
    s.rect(900, y + 48, 266, 100, "#FFFFFF", "#90CAF9", rx=8)
    s.text(1033, y + 78, '{"route":"go_plot",', size=12, bold=True, anchor="middle", fill="#1565C0")
    s.text(1033, y + 104, '"tools":["T1","T2"],', size=12, bold=True, anchor="middle", fill="#1565C0")
    s.text(1033, y + 130, '"value":0.73}', size=12, bold=True, anchor="middle", fill="#1565C0")

    # Example trajectories (numbered steps + chips) — like user ref
    s.text(36, 312, "Example trajectories", size=13, bold=True, fill="#5D4037")

    # Traj 1 go_easy
    s.rect(36, 330, 560, 230, "#FFFFFF", "#66BB6A", rx=10)
    s.rect(50, 344, 120, 28, "#C8E6C9", "#66BB6A", rx=8)
    s.text(110, 363, "SciQA · go_easy", size=12, bold=True, anchor="middle", fill="#2E7D32")
    s.text(50, 398, "1  Route: low u → go_easy", size=12, fill="#333")
    s.text(50, 424, "2  Call:  —  (no Tool Bank)", size=12, fill="#555")
    s.text(50, 450, "3  Observe: caption match", size=12, fill="#555")
    s.text(50, 482, "→ adopt (skip tools)", size=13, bold=True, fill="#1B5E20")
    s.image("chip_easy.png", 420, 360, 150, 150, stroke="#81C784")

    # Traj 2 go_plot
    s.rect(612, 330, 572, 230, "#FFFFFF", "#FFB74D", rx=10)
    s.rect(626, 344, 140, 28, "#FFE0B2", "#FFB74D", rx=8)
    s.text(696, 363, "ChartQA · go_plot", size=12, bold=True, anchor="middle", fill="#E65100")
    s.text(626, 398, "1  Route: mid u → go_plot", size=12, fill="#333")
    s.text(626, 424, "2  Call: T1 ChartDigitize · T2 Table", size=12, fill="#555")
    s.text(626, 450, "3  Observe: fuse numeric briefs", size=12, fill="#555")
    s.text(626, 482, "→ beat VLM-only baseline", size=13, bold=True, fill="#BF360C")
    s.image("chip_hard.png", 1010, 360, 150, 150, stroke="#FFB74D")

    # ════ Tool Bank float (RIGHT) ════
    s.rect(1224, 64, 316, 520, "#E3F2FD", "#1976D2", rx=14, sw=1.8)
    s.text(1382, 96, "Tool Bank ❄", size=15, bold=True, anchor="middle", fill="#0D47A1")
    s.text(1382, 120, "frozen · external experts", size=12, anchor="middle", fill="#1565C0")

    tools = [
        (140, "02_chart.png", "T1 ChartDigitize", "curves → series brief"),
        (250, "03_table.png", "T2 TableExtract", "grid → cell brief"),
        (360, "05_ocr.png", "T3 OCR / caption", "text align brief"),
        (470, "06_uncertainty.png", "T4 Re-ask", "refresh candidates"),
    ]
    for top, icon, title, sub in tools:
        s.rect(1240, top, 284, 96, "#FFFFFF", "#64B5F6", rx=10)
        s.image(icon, 1254, top + 18, 56, 56)
        s.text(1324, top + 36, title, size=13, bold=True, fill="#0D47A1")
        s.text(1324, top + 62, sub, size=12, fill="#455A64")

    s.rect(1240, 580 - 18, 284, 48, "#F8BBD0", "#EC407A", rx=8)
    s.text(1382, 592, "Step B · call / fuse / abstain", size=12, bold=True,
           anchor="middle", fill="#AD1457")

    # connector
    s.line(780, 584, 780, 608, sw=2.4)

    # ════ (b1) SFT ════
    s.rect(18, 608, 760, 272, "#E3F2FD", "#64B5F6", rx=14, sw=1.6)
    s.badge(34, 622, "b1", "#1565C0")
    s.text(96, 644, "Stage 1 · SFT (protocol)", size=14, bold=True, fill="#0D47A1")

    s.rect(40, 668, 230, 70, "#C8E6C9", "#66BB6A", rx=10)
    s.text(155, 696, "Easy-prefer", size=13, bold=True, anchor="middle", fill="#1B5E20")
    s.text(155, 722, "→ go_easy  (schema OK)", size=12, anchor="middle", fill="#2E7D32")

    s.rect(286, 668, 230, 70, "#FFE0B2", "#FFB74D", rx=10)
    s.text(401, 696, "Numeric-prefer", size=13, bold=True, anchor="middle", fill="#E65100")
    s.text(401, 722, "→ go_plot → T1/T2", size=12, anchor="middle", fill="#EF6C00")

    s.rect(532, 668, 224, 70, "#FFCDD2", "#EF9A9A", rx=10)
    s.text(644, 696, "Conflict (few)", size=13, bold=True, anchor="middle", fill="#C62828")
    s.text(644, 722, "reject → re-route", size=12, anchor="middle", fill="#E57373")

    s.rect(40, 758, 716, 100, "#FFFFFF", "#90CAF9", rx=10)
    s.text(56, 792, "Route → Call → Observe → Answer", size=14, bold=True, fill="#1565C0")
    s.text(56, 822, "JSON schema · short LoRA SFT · freeze Tool Bank", size=12, fill="#455A64")
    s.text(56, 846, "No cloning digitizer scores as final labels", size=12, fill="#78909C")

    # ════ (b2) GRPO ════
    s.rect(798, 608, 742, 272, "#EDE7F6", "#9575CD", rx=14, sw=1.6)
    s.badge(814, 622, "b2", "#6A1B9A")
    s.text(876, 644, "Stage 2 · GRPO", size=14, bold=True, fill="#6A1B9A")
    s.image("04_reward.png", 1460, 618, 56, 56)

    # O cards
    s.rect(820, 668, 130, 64, "#E8F5E9", "#66BB6A", rx=8)
    s.math(885, 694, [("O", False), ("1", True), (" ✓", False)], size=13, bold=True,
           fill="#2E7D32", anchor="middle")
    s.text(885, 718, "go_plot+T1", size=11, anchor="middle", fill="#555")

    s.rect(964, 668, 130, 64, "#FFEBEE", "#EF9A9A", rx=8)
    s.math(1029, 694, [("O", False), ("2", True), (" ✗", False)], size=13, bold=True,
           fill="#C62828", anchor="middle")
    s.text(1029, 718, "wrong depth", size=11, anchor="middle", fill="#555")

    s.rect(1108, 668, 130, 64, "#FFEBEE", "#EF9A9A", rx=8)
    s.math(1173, 694, [("O", False), ("G", True), (" ✗", False)], size=13, bold=True,
           fill="#C62828", anchor="middle")
    s.text(1173, 718, "tool spam", size=11, anchor="middle", fill="#555")

    # reward formula
    s.rect(820, 746, 700, 54, "#FFE0B2", "#EF6C00", rx=8)
    s.math(1170, 778, [
        ("R", False), ("=α", False), ("R", False), ("acc", True),
        ("+ρ", False), ("R", False), ("route", True),
        ("+γ", False), ("R", False), ("select", True),
        ("−λ", False), ("R", False), ("cost", True),
    ], size=13, anchor="middle", fill="#BF360C")

    # sub-reward chips
    s.rect(820, 814, 160, 46, "#FFFFFF", "#B39DDB", rx=8)
    s.math(900, 842, [("R", False), ("acc", True), (" final", False)],
           size=12, anchor="middle", fill="#4A148C")
    s.rect(994, 814, 160, 46, "#FFFFFF", "#B39DDB", rx=8)
    s.math(1074, 842, [("R", False), ("route", True), (" depth", False)],
           size=12, anchor="middle", fill="#4A148C")
    s.rect(1168, 814, 160, 46, "#FFFFFF", "#B39DDB", rx=8)
    s.math(1248, 842, [("R", False), ("select", True), (" tools", False)],
           size=12, anchor="middle", fill="#4A148C")
    s.rect(1342, 814, 178, 46, "#FFFFFF", "#B39DDB", rx=8)
    s.math(1431, 842, [("R", False), ("cost", True), (" brake", False)],
           size=12, anchor="middle", fill="#4A148C")

    return s


def main():
    sc = build()
    stem = "plotroute_framework"
    svg = to_svg(sc)
    svg_p, png_p, html = export_svg_png(svg, stem)
    print("SVG", svg_p, svg_p.stat().st_size)
    print("HTML", html)
    # rasterize + pptx done by caller with full perms
    pptx_p = export_pptx(sc, stem, None)
    print("PPTX_partial", pptx_p)


if __name__ == "__main__":
    main()
