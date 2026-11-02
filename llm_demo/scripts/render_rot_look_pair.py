#!/usr/bin/env python3
"""RoT Fig.1 — two truly different look×composition exports.

A. compositions/atar-agent  + looks/agent-panel
B. compositions/network-rail (as stage rails) + looks/sidebar-stage
"""
from __future__ import annotations

import base64
import subprocess
import sys
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "figures"
CHIPS = OUT / "chips"
OUT.mkdir(parents=True, exist_ok=True)
W, H = 1400, 820


def uri(name: str) -> str:
    return "data:image/png;base64," + base64.b64encode((CHIPS / name).read_bytes()).decode()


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

    def rect(self, x, y, w, h, fill, stroke, rx=8, dash=False, sw=1.4):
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

    def image(self, name, x, y, w, h, stroke="#7A8A6A"):
        self.els.append(dict(kind="image", name=name, x=x, y=y, w=w, h=h,
                             stroke=stroke))

    def line(self, x1, y1, x2, y2, sw=1.5, color="#4A6FA5", arrow=True):
        self.els.append(dict(kind="line", x1=x1, y1=y1, x2=x2, y2=y2,
                             sw=sw, color=color, arrow=arrow))


def to_svg(sc: Scene, marker_fill="#333333") -> str:
    parts = [
        f'<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        f'''  <defs>
    <marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M0 0 L10 5 L0 10 z" fill="{marker_fill}"/>
    </marker>
    <filter id="sh"><feDropShadow dx="0" dy="1.5" stdDeviation="1.5" flood-opacity="0.12"/></filter>
    <style>.t{{font-family:Helvetica,Arial,sans-serif;fill:#222}}.tb{{font-weight:700}}.tm{{font-style:italic}}</style>
  </defs>''',
        f'  <rect width="{W}" height="{H}" fill="#FFFFFF"/>',
    ]
    for e in sc.els:
        k = e["kind"]
        if k == "rect":
            dash = ' stroke-dasharray="6 4"' if e["dash"] else ""
            filt = ' filter="url(#sh)"' if e["w"] > 280 else ""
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
                        f'<tspan baseline-shift="sub" font-size="{max(8, e["size"]-3)}" '
                        f'font-style="italic">{esc(t)}</tspan>'
                    )
                else:
                    body.append(esc(t))
            parts.append(
                f'  <text x="{e["x"]}" y="{e["y"]}" class="t" font-size="{e["size"]}" '
                f'fill="{e["fill"]}" style="{weight}{style}" {anc}>{"".join(body)}</text>'
            )
        elif k == "image":
            if not (CHIPS / e["name"]).exists():
                continue
            parts.append(
                f'  <rect x="{e["x"]-1}" y="{e["y"]-1}" width="{e["w"]+2}" height="{e["h"]+2}" '
                f'rx="3" fill="#FFF" stroke="{e["stroke"]}" stroke-width="1.2"/>'
                f'<image href="{uri(e["name"])}" x="{e["x"]}" y="{e["y"]}" width="{e["w"]}" '
                f'height="{e["h"]}" preserveAspectRatio="xMidYMid slice"/>'
            )
        elif k == "line":
            mark = ' marker-end="url(#a)"' if e["arrow"] else ""
            parts.append(
                f'  <line x1="{e["x1"]}" y1="{e["y1"]}" x2="{e["x2"]}" y2="{e["y2"]}" '
                f'stroke="{e.get("color", "#333")}" stroke-width="{e["sw"]}"{mark}/>'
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
        f"<img src='{svg_p.resolve().as_uri()}' width='2800' height='1640' "
        f"style='display:block'/></body></html>",
        encoding="utf-8",
    )
    chrome = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    if Path(chrome).exists():
        subprocess.run(
            [chrome, "--headless", "--disable-gpu", f"--screenshot={png_p}",
             "--window-size=2800,1640", html.resolve().as_uri()],
            check=False, capture_output=True,
        )
    html.unlink(missing_ok=True)
    return svg_p, png_p


def export_pptx(sc: Scene, stem: str, png_p: Path | None, label: str):
    SX, SY = 13.333 / W, 7.5 / H

    def X(v): return int(v * SX * 914400)
    def Y(v): return int(v * SY * 914400)
    def WW(v): return max(1, int(v * SX * 914400))
    def HH(v): return max(1, int(v * SY * 914400))

    def style(run, size, bold=False, italic=False, col="#222222", is_sub=False):
        run.font.name = "Helvetica"
        run.font.size = Pt(max(8, size))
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
            try: sh.adjustments[0] = 0.08
            except Exception: pass
            if e["dash"]:
                ln = sh._element.spPr.find(qn("a:ln"))
                if ln is None:
                    ln = etree.SubElement(sh._element.spPr, qn("a:ln"))
                etree.SubElement(ln, qn("a:prstDash")).set("val", "dash")
        elif k == "text":
            tw = max(60, int(len(e["content"]) * e["size"] * 0.58))
            xv = e["x"] - tw / 2 if e["anchor"] == "middle" else e["x"]
            yv = e["y"] - e["size"] - 2
            b = slide.shapes.add_textbox(X(xv), Y(yv), WW(tw), HH(e["size"] + 10))
            p = b.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if e["anchor"] == "middle" else PP_ALIGN.LEFT
            r = p.add_run(); r.text = e["content"]
            style(r, e["size"], e["bold"], e["italic"], e["fill"])
        elif k == "math":
            tw = 280
            xv = e["x"] - tw / 2 if e["anchor"] == "middle" else e["x"]
            yv = e["y"] - e["size"] - 2
            b = slide.shapes.add_textbox(X(xv), Y(yv), WW(tw), HH(e["size"] + 12))
            p = b.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if e["anchor"] == "middle" else PP_ALIGN.LEFT
            for t, is_sub in e["segs"]:
                r = p.add_run(); r.text = t
                style(r, max(8, e["size"] - 3) if is_sub else e["size"],
                      e["bold"], True if is_sub else e["italic"], e["fill"], is_sub)
        elif k == "image":
            path = CHIPS / e["name"]
            if path.exists():
                slide.shapes.add_picture(str(path), X(e["x"]), Y(e["y"]), WW(e["w"]), HH(e["h"]))
        elif k == "line":
            x1, y1, x2, y2 = e["x1"], e["y1"], e["x2"], e["y2"]
            if abs(x2 - x1) >= abs(y2 - y1):
                left, top, ww, hh = min(x1, x2), y1 - 1.2, max(2, abs(x2 - x1)), 2.4
            else:
                left, top, ww, hh = x1 - 1.2, min(y1, y2), 2.4, max(2, abs(y2 - y1))
            sh = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, X(left), Y(top), WW(ww), HH(hh))
            sh.fill.solid(); sh.fill.fore_color.rgb = rgb(e.get("color", "#333333"))
            sh.line.fill.background()

    if png_p and png_p.exists() and png_p.stat().st_size > 1000:
        proof = prs.slides.add_slide(prs.slide_layouts[6])
        proof.shapes.add_picture(str(png_p), Inches(0), Inches(0), Inches(13.333), Inches(7.5))
        tb = proof.shapes.add_textbox(Inches(0.15), Inches(7.15), Inches(10), Inches(0.3))
        r = tb.text_frame.paragraphs[0].add_run()
        r.text = f"PNG proof · {label}"
        r.font.size = Pt(10); r.font.name = "Helvetica"; r.font.color.rgb = rgb("#555555")

    pptx_p = OUT / f"{stem}_editable.pptx"
    prs.save(pptx_p)
    prs.save(OUT / f"{stem}.pptx")
    return pptx_p


# ═══════════════════════════════════════════════════════════════════════════
# A · atar-agent + agent-panel
# ═══════════════════════════════════════════════════════════════════════════

def build_A() -> Scene:
    s = Scene()
    # Title
    s.text(24, 26, "Fig. 1. Router-of-Thoughts (RoT) — Agentic confidence-gated reasoning",
           size=16, bold=True)
    s.text(24, 46, "A · compositions/atar-agent  +  looks/agent-panel", size=11, fill="#666666")
    s.text(1100, 26, "🔥 LoRA", size=11, fill="#555555")
    s.text(1180, 26, "❄ Frozen tools", size=11, fill="#555555")

    # Cream inference shell
    s.rect(16, 56, 1368, 430, "#FFF8E1", "#E0C86A", rx=14, sw=1.8)
    s.text(36, 82, "ATAR-style inference panel — estimate u(x), then Think → Route → Execute",
           size=13, bold=True, fill="#5D4E00")

    # Input
    s.image("query.png", 40, 110, 100, 72, "#C9A227")
    s.text(90, 202, "Query x", size=12, bold=True, anchor="middle")
    s.rect(40, 214, 100, 52, "#FFFDE7", "#C9A227", rx=6)
    s.math(90, 236, [("u", False), ("(x)", False)], size=13, anchor="middle")
    s.text(90, 256, "uncertainty", size=10, fill="#666666", anchor="middle")
    s.image("uncertainty.png", 48, 278, 84, 54, "#C9A227")

    s.line(148, 200, 188, 200, color="#8D6E00")

    # Dashed agent loop
    s.rect(188, 100, 520, 280, "#FFFDE7", "#5B9BD5", rx=10, dash=True, sw=1.6)
    s.text(448, 124, "Agent loop (dashed)", size=12, bold=True, fill="#1565C0", anchor="middle")

    # Think
    s.rect(210, 140, 140, 70, "#BBDEFB", "#1976D2", rx=8)
    s.text(280, 168, "Thinking", size=13, bold=True, anchor="middle", fill="#0D47A1")
    s.text(280, 192, "logical route plan", size=11, fill="#1565C0", anchor="middle")

    s.line(355, 175, 390, 175, color="#1976D2")

    # Route (peach hero inside cream — one accent)
    s.rect(390, 140, 150, 70, "#FFE0B2", "#E65100", rx=8, sw=1.8)
    s.text(465, 164, "Route 🔥", size=13, bold=True, anchor="middle", fill="#BF360C")
    s.text(465, 188, "fast / slow / tool", size=11, fill="#E65100", anchor="middle")

    s.line(545, 175, 580, 175, color="#1976D2")

    # Call / Execute
    s.rect(580, 140, 110, 70, "#FFCDD2", "#C62828", rx=8)
    s.text(635, 168, "Execute", size=13, bold=True, anchor="middle", fill="#B71C1C")
    s.text(635, 192, "path actions", size=11, fill="#C62828", anchor="middle")

    # Observe / consolidate under
    s.rect(300, 240, 280, 56, "#FFF59D", "#F9A825", rx=8)
    s.text(440, 264, "Observation / Consolidate", size=12, bold=True, anchor="middle", fill="#F57F17")
    s.text(440, 284, "fuse drafts · abstain only on conflict", size=11, fill="#6D4C00", anchor="middle")

    # Arrow back dashed feel via labels
    s.text(250, 320, "↺ re-think if evidence weak", size=11, italic=True, fill="#1565C0")

    # Route chips
    s.rect(210, 340, 70, 28, "#C8E6C9", "#2E7D32", rx=5)
    s.text(245, 360, "fast", size=11, bold=True, anchor="middle", fill="#1B5E20")
    s.rect(290, 340, 70, 28, "#BBDEFB", "#1565C0", rx=5)
    s.text(325, 360, "slow", size=11, bold=True, anchor="middle", fill="#0D47A1")
    s.rect(370, 340, 70, 28, "#FFCDD2", "#C62828", rx=5)
    s.text(405, 360, "tool", size=11, bold=True, anchor="middle", fill="#B71C1C")
    s.text(460, 360, "Step A by u(x) · Policy = Qwen2.5-7B + LoRA", size=11, fill="#555555")

    # Trajectory timeline
    s.text(40, 400, "Trajectory timeline", size=12, bold=True, fill="#5D4E00")
    # cell 1
    s.rect(40, 412, 200, 58, "#E3F2FD", "#64B5F6", rx=6, dash=True)
    s.text(52, 434, "<Think> low u →", size=11, bold=True, fill="#1565C0")
    s.text(52, 456, "TriviaQA · think_fast", size=11, fill="#333333")
    # cell 2
    s.rect(250, 412, 200, 58, "#FFF9C4", "#FBC02D", rx=6, dash=True)
    s.text(262, 434, "<Think> mid u →", size=11, bold=True, fill="#F57F17")
    s.text(262, 456, "GSM8K · self_consist(3)", size=11, fill="#333333")
    # cell 3
    s.rect(460, 412, 220, 58, "#FFCDD2", "#E57373", rx=6, dash=True)
    s.text(472, 434, "<tool_call> T1 →", size=11, bold=True, fill="#C62828")
    s.text(472, 456, "HotpotQA · fuse → answer", size=11, fill="#333333")

    # Floating Tools panel (blue)
    s.rect(740, 100, 620, 360, "#BBDEFB", "#1976D2", rx=12, sw=1.8)
    s.text(760, 128, "Tools  (floating panel)  ❄", size=14, bold=True, fill="#0D47A1")
    s.text(760, 150, "22-style bank → here T1 / T2 / T3 · never in weights", size=11, fill="#1565C0")

    s.rect(760, 168, 180, 120, "#E3F2FD", "#1976D2", rx=8)
    s.text(850, 196, "T1 Retriever", size=12, bold=True, anchor="middle", fill="#0D47A1")
    s.image("retrieve.png", 798, 210, 104, 56, "#1976D2")

    s.rect(960, 168, 180, 120, "#E3F2FD", "#1976D2", rx=8)
    s.text(1050, 196, "T2 Code Sandbox", size=12, bold=True, anchor="middle", fill="#0D47A1")
    s.text(1050, 236, "short Python", size=12, bold=True, anchor="middle")
    s.text(1050, 260, "stdout brief", size=11, fill="#1565C0", anchor="middle")

    s.rect(1160, 168, 180, 120, "#E3F2FD", "#1976D2", rx=8)
    s.text(1250, 196, "T3 Calculator", size=12, bold=True, anchor="middle", fill="#0D47A1")
    s.text(1250, 236, "exact arith", size=12, bold=True, anchor="middle")
    s.text(1250, 260, "numeric brief", size=11, fill="#1565C0", anchor="middle")

    s.rect(760, 308, 580, 128, "#E3F2FD", "#64B5F6", rx=8, dash=True)
    s.text(780, 336, "Only on think_tool", size=12, bold=True, fill="#0D47A1")
    s.text(780, 362, "call_tool(t) → evidence brief → continue decode", size=12, fill="#333333")
    s.text(780, 388, "Token legend:", size=11, bold=True, fill="#333333")
    s.rect(900, 372, 28, 18, "#1976D2", "#1976D2", rx=3)
    s.text(936, 386, "Text", size=11, fill="#333333")
    s.rect(990, 372, 28, 18, "#C62828", "#C62828", rx=3)
    s.text(1026, 386, "Tool", size=11, fill="#333333")
    s.rect(1080, 372, 28, 18, "#F9A825", "#F9A825", rx=3)
    s.text(1116, 386, "Image/chip", size=11, fill="#333333")
    s.text(780, 420, "Abstain = rare brake, not the main skill", size=11, fill="#555555")

    # Bottom training: blue SFT + purple RL
    s.rect(16, 504, 670, 292, "#E3F2FD", "#64B5F6", rx=14, sw=1.6)
    s.text(36, 534, "Stage 1 · General protocol SFT", size=14, bold=True, fill="#0D47A1")
    s.rect(36, 556, 630, 210, "#FFFFFF", "#90CAF9", rx=8)
    s.text(56, 586, "Teach JSON schema", size=13, bold=True)
    s.text(56, 614, "think_* · call_tool · self_consist · fuse · abstain", size=12, fill="#333333")
    s.text(56, 644, "Demos: low→fast · mid→slow · high→tool", size=12, fill="#1565C0")
    s.text(56, 674, "Few conflict demos → abstain", size=12, fill="#333333")
    s.text(56, 704, "No cloning retrieval scores as labels", size=11, fill="#555555")
    s.text(56, 734, "Teacher–student style protocol only (short)", size=11, fill="#555555")

    s.rect(704, 504, 680, 292, "#EDE7F6", "#9575CD", rx=14, sw=1.6)
    s.text(724, 534, "Stage 2 · Forensic / route RL (GRPO) 🔥", size=14, bold=True, fill="#4527A0")
    s.rect(724, 556, 640, 210, "#FFFFFF", "#B39DDB", rx=8)
    s.math(744, 590,
           [("R = α", False), ("R", False), ("acc", True), (" + ρ", False),
            ("R", False), ("route", True), (" + γ", False), ("R", False), ("cal", True),
            (" − λ", False), ("R", False), ("cost", True)],
           size=13, fill="#4527A0")
    s.text(744, 626, "acc largest · route large · cal medium · cost small", size=12, fill="#333333")
    s.text(744, 656, "Penalize collapse to one path · spare tool / large k", size=12, fill="#333333")
    s.text(744, 686, "Daily: estimate u → route → execute → answer", size=12, fill="#5E35B1")
    s.text(744, 716, "Structured evidence: correctness + calibration", size=11, fill="#555555")
    s.text(744, 742, "Curriculum prior over fast/slow/tool (λ)", size=11, fill="#555555")

    return s


# ═══════════════════════════════════════════════════════════════════════════
# B · stage rails + sidebar-stage look
# ═══════════════════════════════════════════════════════════════════════════

def build_B() -> Scene:
    s = Scene()
    s.text(24, 26, "Fig. 1. Router-of-Thoughts — staged uncertainty → route → train",
           size=16, bold=True)
    s.text(24, 46, "B · compositions/network-rail (stage rails)  +  looks/sidebar-stage",
           size=11, fill="#666666")
    s.text(1120, 26, "🔥 LoRA Router", size=11, fill="#555555")
    s.text(1250, 26, "❄ Tools", size=11, fill="#555555")

    # ----- Stage 1 green -----
    s.rect(70, 60, 1310, 220, "#E8F5E9", "#66A86A", rx=12, dash=True, sw=1.8)
    # sidebar
    s.rect(16, 60, 48, 220, "#C8E6C9", "#2E7D32", rx=10)
    s.text(40, 140, "Stage 1", size=13, bold=True, fill="#1B5E20", anchor="middle")
    s.text(40, 165, "Encode", size=11, fill="#2E7D32", anchor="middle")
    s.text(40, 185, "& u(x)", size=11, fill="#2E7D32", anchor="middle")

    s.text(90, 88, "Feature / uncertainty estimation", size=13, bold=True, fill="#1B5E20")
    s.rect(90, 108, 160, 150, "#FFFFFF", "#66A86A", rx=8)
    s.text(170, 132, "1 · Encode ❄", size=12, bold=True, anchor="middle", fill="#1B5E20")
    s.image("query.png", 110, 148, 120, 70, "#66A86A")
    s.text(170, 242, "backbone frozen", size=11, fill="#555555", anchor="middle")

    s.line(258, 180, 290, 180, color="#2E7D32")

    s.rect(290, 108, 200, 150, "#FFFFFF", "#66A86A", rx=8)
    s.text(390, 132, "2 · LoRA Router 🔥", size=12, bold=True, anchor="middle", fill="#1B5E20")
    s.image("uncertainty.png", 330, 148, 120, 70, "#66A86A")
    s.math(390, 242, [("u", False), ("(x) ∈ [0,1]", False)], size=12, anchor="middle")

    s.line(498, 180, 530, 180, color="#2E7D32")

    # mini "feature strength" bars like ref
    s.rect(530, 108, 240, 150, "#FFFFFF", "#66A86A", rx=8, dash=True)
    s.text(650, 132, "Route prior (schematic)", size=12, bold=True, anchor="middle", fill="#1B5E20")
    s.text(550, 160, "fast", size=11, fill="#333333")
    s.rect(600, 150, 140, 14, "#A5D6A7", "#66A86A", rx=3)
    s.text(550, 190, "slow", size=11, fill="#333333")
    s.rect(600, 180, 100, 14, "#81C784", "#66A86A", rx=3)
    s.text(550, 220, "tool", size=11, fill="#333333")
    s.rect(600, 210, 70, 14, "#66BB6A", "#66A86A", rx=3)
    s.text(650, 246, "not forced depth", size=11, fill="#555555", anchor="middle")

    s.line(778, 180, 810, 180, color="#2E7D32")

    s.rect(810, 108, 540, 150, "#FFFFFF", "#66A86A", rx=8)
    s.text(830, 136, "Policy LLM = Qwen2.5-7B-Instruct + LoRA Router", size=12, bold=True, fill="#1B5E20")
    s.text(830, 166, "Step A select: think_fast / think_slow / think_tool", size=12, fill="#333333")
    s.text(830, 196, "❄ backbone · 🔥 router only", size=12, fill="#2E7D32")
    s.text(830, 226, "Output of Stage 1: route decision + u(x)", size=12, fill="#555555")

    # outer arrow Stage1 → Stage2
    s.line(1360, 280, 1360, 300, color="#2E7D32", arrow=False)
    s.line(1360, 300, 40, 300, color="#2E7D32", arrow=False)
    s.line(40, 300, 40, 318, color="#2E7D32")

    # ----- Stage 2 blue -----
    s.rect(70, 318, 1310, 230, "#E3F2FD", "#5B9BD5", rx=12, dash=True, sw=1.8)
    s.rect(16, 318, 48, 230, "#BBDEFB", "#1565C0", rx=10)
    s.text(40, 400, "Stage 2", size=13, bold=True, fill="#0D47A1", anchor="middle")
    s.text(40, 425, "Execute", size=11, fill="#1565C0", anchor="middle")
    s.text(40, 445, "paths", size=11, fill="#1565C0", anchor="middle")

    s.text(90, 346, "Adaptive execution rail (network-rail inside blue stage)", size=13, bold=True, fill="#0D47A1")

    s.rect(90, 368, 200, 158, "#FFFFFF", "#5B9BD5", rx=8)
    s.text(190, 396, "3a · Fast path", size=12, bold=True, anchor="middle", fill="#0D47A1")
    s.text(190, 424, "short decode → answer", size=11, fill="#333333", anchor="middle")
    s.text(190, 450, "skip tools / CoT", size=11, fill="#555555", anchor="middle")
    s.text(190, 486, "TriviaQA easy", size=11, bold=True, fill="#2E7D32", anchor="middle")

    s.line(298, 440, 320, 440, color="#1565C0")

    s.rect(320, 368, 220, 158, "#FFFFFF", "#5B9BD5", rx=8)
    s.text(430, 396, "3b · Slow path", size=12, bold=True, anchor="middle", fill="#0D47A1")
    s.text(430, 424, "CoT + self_consist(k)", size=11, fill="#333333", anchor="middle")
    s.image("cot_draft.png", 390, 440, 80, 48, "#5B9BD5")
    s.text(430, 510, "GSM8K medium", size=11, bold=True, fill="#1565C0", anchor="middle")

    s.line(548, 440, 570, 440, color="#1565C0")

    s.rect(570, 368, 240, 158, "#FFFFFF", "#5B9BD5", rx=8)
    s.text(690, 396, "3c · Tool path ❄", size=12, bold=True, anchor="middle", fill="#0D47A1")
    s.text(690, 424, "call_tool → brief → answer", size=11, fill="#333333", anchor="middle")
    s.image("retrieve.png", 650, 440, 80, 48, "#5B9BD5")
    s.text(690, 510, "HotpotQA hard · T1", size=11, bold=True, fill="#C62828", anchor="middle")

    s.line(818, 440, 840, 440, color="#1565C0")

    s.rect(840, 368, 200, 158, "#FFFFFF", "#5B9BD5", rx=8)
    s.text(940, 396, "4 · Output", size=12, bold=True, anchor="middle", fill="#0D47A1")
    s.rect(860, 416, 160, 36, "#C8E6C9", "#2E7D32", rx=6)
    s.text(940, 440, "Answer y", size=12, bold=True, anchor="middle", fill="#1B5E20")
    s.rect(860, 464, 160, 40, "#FFCDD2", "#E07060", rx=6, dash=True)
    s.text(940, 490, "abstain (rare)", size=11, bold=True, anchor="middle", fill="#C62828")

    s.rect(1060, 368, 300, 158, "#FFFFFF", "#5B9BD5", rx=8, dash=True)
    s.text(1080, 396, "Tool Bank ❄", size=12, bold=True, fill="#0D47A1")
    s.text(1080, 424, "T1 Retriever · top-m", size=12, fill="#333333")
    s.text(1080, 452, "T2 Code sandbox", size=12, fill="#333333")
    s.text(1080, 480, "T3 Calculator", size=12, fill="#333333")
    s.text(1080, 508, "external · not in weights", size=11, fill="#555555")

    # outer arrow to stage 3
    s.line(1360, 548, 1360, 568, color="#1565C0", arrow=False)
    s.line(1360, 568, 40, 568, color="#1565C0", arrow=False)
    s.line(40, 568, 40, 586, color="#1565C0")

    # ----- Stage 3 orange -----
    s.rect(70, 586, 1310, 214, "#FBE9E7", "#E07060", rx=12, dash=True, sw=1.8)
    s.rect(16, 586, 48, 214, "#FFCCBC", "#D84315", rx=10)
    s.text(40, 660, "Stage 3", size=13, bold=True, fill="#BF360C", anchor="middle")
    s.text(40, 685, "Train", size=11, fill="#E64A19", anchor="middle")
    s.text(40, 705, "🔥", size=14, anchor="middle")

    s.text(90, 614, "Model fine-tuning & objective", size=13, bold=True, fill="#BF360C")

    s.rect(90, 636, 400, 140, "#FFFFFF", "#E07060", rx=8)
    s.text(110, 664, "SFT (short) 🔥", size=13, bold=True, fill="#BF360C")
    s.text(110, 694, "schema + route demos", size=12, fill="#333333")
    s.text(110, 722, "low→fast · mid→slow · high→tool", size=12, fill="#333333")
    s.text(110, 750, "no retrieval-score cloning", size=11, fill="#555555")

    s.rect(510, 636, 850, 140, "#FFFFFF", "#E07060", rx=8)
    s.text(530, 664, "GRPO 🔥", size=13, bold=True, fill="#BF360C")
    s.math(530, 696,
           [("R = α", False), ("R", False), ("acc", True), (" + ρ", False),
            ("R", False), ("route", True), (" + γ", False), ("R", False), ("cal", True),
            (" − λ", False), ("R", False), ("cost", True)],
           size=13, fill="#BF360C")
    s.text(530, 728, "acc largest · route large · cal medium · cost small", size=12, fill="#333333")
    s.text(530, 754, "Penalize path collapse · spare tools / large k · daily: u → route → execute → answer",
           size=11, fill="#555555")

    return s


def run(builder, stem, label, marker="#333333"):
    sc = builder()
    svg = to_svg(sc, marker)
    svg_p, png_p = export_svg_png(svg, stem)
    pptx_p = export_pptx(sc, stem, png_p, label)
    print(label)
    print(" ", svg_p, svg_p.stat().st_size)
    print(" ", png_p, png_p.stat().st_size if png_p.exists() else 0)
    print(" ", pptx_p, pptx_p.stat().st_size)
    return png_p, pptx_p


def main():
    run(build_A, "rot_A_agent_panel",
        "A · atar-agent + agent-panel", marker="#8D6E00")
    run(build_B, "rot_B_sidebar_stage",
        "B · stage-rails + sidebar-stage", marker="#1565C0")


if __name__ == "__main__":
    main()
