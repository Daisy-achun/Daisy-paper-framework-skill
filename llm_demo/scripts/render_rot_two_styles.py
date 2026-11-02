#!/usr/bin/env python3
"""Router-of-Thoughts Fig.1 — two style packs for user choice.

A. atar-agent  — inference loop + Tool Bank + trajectories + train strip
B. network-rail — L→R rail + right GRPO inset

Same-source: each style builds SVG then native PPTX from the same element list.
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

W, H = 1400, 780


def uri(name: str) -> str:
    return "data:image/png;base64," + base64.b64encode((CHIPS / name).read_bytes()).decode()


def rgb(c: str) -> RGBColor:
    c = c.lstrip("#")
    if len(c) == 3:
        c = "".join(ch * 2 for ch in c)
    return RGBColor(int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16))


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


# ── SVG helpers that also record PPTX primitives ─────────────────────────────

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

    def line(self, x1, y1, x2, y2, sw=1.5, arrow=True):
        self.els.append(dict(kind="line", x1=x1, y1=y1, x2=x2, y2=y2,
                             sw=sw, arrow=arrow))


def to_svg(sc: Scene, title_extra: str = "") -> str:
    parts = [
        f'<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        '''  <defs>
    <marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M0 0 L10 5 L0 10 z" fill="#4A6FA5"/>
    </marker>
    <filter id="sh"><feDropShadow dx="0" dy="1" stdDeviation="1.2" flood-opacity="0.08"/></filter>
    <style>.t{font-family:Helvetica,Arial,sans-serif;fill:#222}.tb{font-weight:700}.tm{font-style:italic}</style>
  </defs>''',
        f'  <rect width="{W}" height="{H}" fill="#FFFFFF"/>',
    ]
    for e in sc.els:
        k = e["kind"]
        if k == "rect":
            dash = ' stroke-dasharray="5 3"' if e["dash"] else ""
            filt = ' filter="url(#sh)"' if e["w"] > 400 else ""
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
            path = CHIPS / e["name"]
            if not path.exists():
                continue
            href = uri(e["name"])
            parts.append(
                f'  <rect x="{e["x"]-1}" y="{e["y"]-1}" width="{e["w"]+2}" height="{e["h"]+2}" '
                f'rx="3" fill="#FFF" stroke="{e["stroke"]}" stroke-width="1.2"/>'
                f'<image href="{href}" x="{e["x"]}" y="{e["y"]}" width="{e["w"]}" height="{e["h"]}" '
                f'preserveAspectRatio="xMidYMid slice"/>'
            )
        elif k == "line":
            mark = ' marker-end="url(#a)"' if e["arrow"] else ""
            parts.append(
                f'  <line x1="{e["x1"]}" y1="{e["y1"]}" x2="{e["x2"]}" y2="{e["y2"]}" '
                f'stroke="#4A6FA5" stroke-width="{e["sw"]}"{mark}/>'
            )
    parts.append("</svg>")
    out = "\n".join(parts)
    assert "<!--" not in out
    return out


def export_svg_png(svg_text: str, stem: str):
    svg_p = OUT / f"{stem}.svg"
    png_p = OUT / f"{stem}.png"
    svg_p.write_text(svg_text, encoding="utf-8")
    html = OUT / f"_tmp_{stem}.html"
    html.write_text(
        "<!DOCTYPE html><html><body style='margin:0;background:#fff'>"
        f"<img src='{svg_p.as_uri()}' width='2800' height='1560' style='display:block'/>"
        "</body></html>",
        encoding="utf-8",
    )
    chrome = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    if Path(chrome).exists():
        subprocess.run(
            [chrome, "--headless", "--disable-gpu", f"--screenshot={png_p}",
             "--window-size=2800,1560", html.as_uri()],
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
            tw = 260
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
                left, top, ww, hh = min(x1, x2), y1 - 1, max(2, abs(x2 - x1)), 2
            else:
                left, top, ww, hh = x1 - 1, min(y1, y2), 2, max(2, abs(y2 - y1))
            sh = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, X(left), Y(top), WW(ww), HH(hh))
            sh.fill.solid(); sh.fill.fore_color.rgb = rgb("#4A6FA5")
            sh.line.fill.background()

    if png_p and png_p.exists():
        proof = prs.slides.add_slide(prs.slide_layouts[6])
        proof.shapes.add_picture(str(png_p), Inches(0), Inches(0), Inches(13.333), Inches(7.5))
        tb = proof.shapes.add_textbox(Inches(0.15), Inches(7.15), Inches(8), Inches(0.3))
        r = tb.text_frame.paragraphs[0].add_run()
        r.text = f"PNG proof · {label}"
        r.font.size = Pt(10); r.font.name = "Helvetica"; r.font.color.rgb = rgb("#555555")

    pptx_p = OUT / f"{stem}_editable.pptx"
    prs.save(pptx_p)
    prs.save(OUT / f"{stem}.pptx")
    return pptx_p


# ═══════════════════════════════════════════════════════════════════════════
# Style A — atar-agent
# ═══════════════════════════════════════════════════════════════════════════

def build_style_a() -> Scene:
    s = Scene()
    # Title + legend
    s.text(24, 28, "Fig. 1. Router-of-Thoughts (RoT): Confidence-Gated Reasoning",
           size=17, bold=True)
    s.text(1080, 24, "🔥 Trainable / LoRA", size=11, fill="#555555")
    s.text(1240, 24, "❄ Frozen tools", size=11, fill="#555555")

    # Inference shell
    s.rect(16, 40, 1368, 470, "#FFF8EC", "#E0D2B8", rx=12)
    s.text(32, 66, "(a) Inference — estimate uncertainty, then route", size=14, bold=True)

    # Query
    s.image("query.png", 40, 90, 110, 84, "#7A8A6A")
    s.text(95, 196, "Query x", size=12, bold=True, anchor="middle")
    s.rect(40, 210, 110, 48, "#D6E6F5", "#5B7A9D", rx=6)
    s.math(95, 232, [("u", False), ("(x)", False)], size=14, bold=True, italic=True, anchor="middle")
    s.text(95, 250, "uncertainty", size=10, fill="#555555", anchor="middle")
    s.image("uncertainty.png", 48, 272, 94, 60, "#5B7A9D")
    s.text(95, 352, "probe → route", size=11, fill="#555555", anchor="middle")

    s.line(154, 160, 196, 180)

    # Policy hero
    s.rect(196, 86, 240, 390, "#F7D6C8", "#C48B6A", rx=10, sw=2.0)
    s.text(316, 114, "Policy LLM 🔥", size=14, bold=True, anchor="middle")
    s.text(316, 136, "Qwen2.5-7B + LoRA", size=12, fill="#444444", anchor="middle")

    s.rect(226, 156, 180, 36, "#FAD7C5", "#C48B6A", rx=6)
    s.text(316, 180, "Step A · Route think_*", size=12, bold=True, anchor="middle")
    s.rect(226, 204, 54, 34, "#FFFFFF", "#5A9A5A", rx=5)
    s.text(253, 226, "fast", size=11, bold=True, anchor="middle")
    s.rect(288, 204, 54, 34, "#FFFFFF", "#5B7A9D", rx=5)
    s.text(315, 226, "slow", size=11, bold=True, anchor="middle")
    s.rect(350, 204, 54, 34, "#FFFFFF", "#C47A8A", rx=5)
    s.text(377, 226, "tool", size=11, bold=True, anchor="middle")

    s.rect(226, 252, 180, 36, "#D8F0D8", "#5A9A5A", rx=6)
    s.text(316, 276, "Step B · Execute path", size=12, bold=True, anchor="middle")
    s.text(316, 302, "call_tool · self_consist(k) · answer", size=11, fill="#444444", anchor="middle")

    s.rect(226, 320, 180, 36, "#D6E6F5", "#5B7A9D", rx=6)
    s.text(316, 344, "Consolidate", size=12, bold=True, anchor="middle")
    s.text(316, 368, "fuse  ·  abstain (rare)", size=11, fill="#444444", anchor="middle")

    s.rect(226, 390, 180, 64, "#FFFFFF", "#C48B6A", rx=6, dash=True)
    s.text(316, 416, "how hard is x?", size=12, italic=True, fill="#6A5A40", anchor="middle")
    s.text(316, 438, "not forced depth", size=11, fill="#555555", anchor="middle")

    s.line(440, 220, 480, 220)

    # Trajectories
    s.text(490, 100, "Example trajectories", size=13, bold=True)

    # fast card
    s.rect(480, 112, 280, 118, "#EAF6EA", "#7AAA7A", rx=8, dash=True)
    s.text(494, 136, "TriviaQA · easy", size=12, bold=True)
    s.math(494, 160, [("think", False), ("fast", True), ("  ·  low u(x)", False)], size=12, italic=False)
    s.text(494, 184, "direct answer · skip tools", size=11, fill="#444444")
    s.image("query.png", 690, 140, 52, 52, "#7AAA7A")

    # slow card
    s.rect(480, 242, 280, 118, "#E3F2FD", "#64B5F6", rx=8, dash=True)
    s.text(494, 266, "GSM8K · medium", size=12, bold=True)
    s.math(494, 290, [("think", False), ("slow", True), ("  ·  CoT", False)], size=12, italic=False)
    s.text(494, 314, "self_consist(k=3) → vote", size=11, fill="#444444")
    s.image("cot_draft.png", 690, 270, 52, 52, "#64B5F6")

    # tool card
    s.rect(480, 372, 280, 90, "#FCE8EC", "#E08090", rx=8, dash=True)
    s.text(494, 396, "HotpotQA · hard", size=12, bold=True)
    s.math(494, 420, [("think", False), ("tool", True), ("  ·  T1 retrieve", False)], size=12, italic=False)
    s.text(494, 444, "fuse evidence → answer", size=11, fill="#444444")

    s.line(764, 280, 800, 280)

    # Tool Bank
    s.rect(800, 112, 560, 350, "#EEF5F0", "#8AAE9A", rx=10)
    s.text(820, 142, "Tool Bank ❄  (frozen, external)", size=14, bold=True)
    s.rect(820, 160, 160, 140, "#FFFFFF", "#5A9A5A", rx=8)
    s.text(900, 188, "T1 Retriever", size=12, bold=True, anchor="middle")
    s.text(900, 212, "top-m passages", size=11, fill="#555555", anchor="middle")
    s.image("retrieve.png", 848, 228, 104, 56, "#5A9A5A")

    s.rect(1000, 160, 160, 140, "#FFFFFF", "#5B7A9D", rx=8)
    s.text(1080, 188, "T2 Code Sandbox", size=12, bold=True, anchor="middle")
    s.text(1080, 212, "short Python", size=11, fill="#555555", anchor="middle")
    s.text(1080, 248, "stdout brief", size=12, bold=True, fill="#2A6A4A", anchor="middle")
    s.text(1080, 276, "❄ frozen", size=11, fill="#555555", anchor="middle")

    s.rect(1180, 160, 160, 140, "#FFFFFF", "#C48B6A", rx=8)
    s.text(1260, 188, "T3 Calculator", size=12, bold=True, anchor="middle")
    s.text(1260, 212, "exact arithmetic", size=11, fill="#555555", anchor="middle")
    s.text(1260, 248, "numeric brief", size=12, bold=True, fill="#6A5A40", anchor="middle")
    s.text(1260, 276, "❄ frozen", size=11, fill="#555555", anchor="middle")

    s.rect(820, 318, 520, 120, "#FFFFFF", "#8AAE9A", rx=8, dash=True)
    s.text(840, 348, "Only on think_tool path", size=12, bold=True)
    s.text(840, 374, "call_tool(t) → evidence brief → continue decode", size=12, fill="#444444")
    s.text(840, 402, "Weights never include T1–T3", size=11, fill="#555555")
    s.text(840, 424, "Abstain only on multi-source conflict", size=11, fill="#555555")

    # Training strip
    s.rect(16, 528, 1368, 230, "#F4F6F8", "#C8D0D8", rx=12)
    s.text(32, 556, "(b) Training — short SFT protocol, then GRPO", size=14, bold=True)

    s.rect(40, 576, 420, 156, "#FFFFFF", "#B0B8C0", rx=8)
    s.text(56, 604, "Stage 1 · SFT", size=13, bold=True)
    s.text(56, 632, "Teach JSON schema: think_* / call_tool /", size=12, fill="#333333")
    s.text(56, 656, "self_consist / fuse / abstain", size=12, fill="#333333")
    s.text(56, 688, "Main demos: low→fast · mid→slow · high→tool", size=11, fill="#555555")
    s.text(56, 712, "No cloning retrieval scores as labels", size=11, fill="#555555")

    s.rect(480, 576, 880, 156, "#FFFFFF", "#C48B6A", rx=8, sw=1.8)
    s.text(500, 604, "Stage 2 · GRPO 🔥", size=13, bold=True)
    s.math(500, 636,
           [("R = α", False), ("R", False), ("acc", True), (" + ρ", False),
            ("R", False), ("route", True), (" + γ", False), ("R", False), ("cal", True),
            (" − λ", False), ("R", False), ("cost", True)],
           size=13)
    s.text(500, 668, "acc  largest · route  large · cal  medium · cost  small", size=12, fill="#444444")
    s.text(500, 696, "Penalize collapse to one path · spare tool / large k", size=11, fill="#555555")
    s.text(500, 720, "Daily traj: estimate u → route → execute → answer", size=11, fill="#555555")

    return s


# ═══════════════════════════════════════════════════════════════════════════
# Style B — network-rail
# ═══════════════════════════════════════════════════════════════════════════

def build_style_b() -> Scene:
    s = Scene()
    s.text(24, 28, "Fig. 1. Router-of-Thoughts: Uncertainty → Route → Execute",
           size=17, bold=True)
    s.text(1020, 24, "🔥 LoRA Router", size=11, fill="#555555")
    s.text(1160, 24, "❄ Backbone / Tools", size=11, fill="#555555")
    s.rect(1320, 12, 14, 14, "#FAD7C5", "#C48B6A", rx=2)
    s.text(1340, 24, "Novel", size=11, fill="#555555")

    # Main rail shell
    s.rect(16, 44, 920, 470, "#FFF8EC", "#E0D2B8", rx=12)
    s.text(32, 72, "(a) Inference rail", size=14, bold=True)

    # 1 Encode
    s.rect(36, 96, 160, 380, "#D6E6F5", "#5B7A9D", rx=8)
    s.text(116, 128, "1 · Encode", size=13, bold=True, anchor="middle")
    s.text(116, 152, "Backbone ❄", size=11, fill="#444444", anchor="middle")
    s.image("query.png", 56, 172, 120, 80, "#5B7A9D")
    s.rect(52, 270, 128, 44, "#FFFFFF", "#5B7A9D", rx=6)
    s.text(116, 298, "hidden h", size=12, bold=True, italic=True, anchor="middle")
    s.text(116, 340, "frozen trunk", size=11, fill="#555555", anchor="middle")
    s.text(116, 366, "question x", size=11, fill="#555555", anchor="middle")

    s.line(200, 286, 230, 286)

    # 2 Router hero
    s.rect(230, 96, 200, 380, "#F7D6C8", "#C48B6A", rx=8, sw=2.0)
    s.text(330, 128, "2 · Router 🔥", size=13, bold=True, anchor="middle")
    s.text(330, 152, "LoRA on Policy", size=11, fill="#444444", anchor="middle")
    s.image("uncertainty.png", 270, 170, 120, 72, "#C48B6A")
    s.rect(250, 258, 160, 48, "#FFFFFF", "#C48B6A", rx=6)
    s.math(330, 288, [("u", False), ("(x) ∈ [0,1]", False)], size=13, anchor="middle")
    s.text(330, 330, "Step A select:", size=12, bold=True, anchor="middle")
    s.rect(250, 344, 48, 36, "#FFFFFF", "#5A9A5A", rx=5)
    s.text(274, 368, "fast", size=11, bold=True, anchor="middle")
    s.rect(306, 344, 48, 36, "#FFFFFF", "#5B7A9D", rx=5)
    s.text(330, 368, "slow", size=11, bold=True, anchor="middle")
    s.rect(362, 344, 48, 36, "#FFFFFF", "#C47A8A", rx=5)
    s.text(386, 368, "tool", size=11, bold=True, anchor="middle")
    s.text(330, 412, "confidence gate", size=11, italic=True, fill="#6A5A40", anchor="middle")
    s.text(330, 438, "novel module", size=11, fill="#555555", anchor="middle")

    s.line(434, 200, 464, 160)
    s.line(434, 286, 464, 286)
    s.line(434, 370, 464, 410)

    # 3 Three parallel executors
    s.rect(464, 96, 220, 110, "#EAF6EA", "#7AAA7A", rx=8)
    s.text(574, 124, "3a · Fast path", size=12, bold=True, anchor="middle")
    s.text(574, 148, "short decode → answer", size=11, fill="#444444", anchor="middle")
    s.text(574, 176, "skip tools / CoT", size=11, fill="#555555", anchor="middle")

    s.rect(464, 220, 220, 120, "#E3F2FD", "#64B5F6", rx=8)
    s.text(574, 248, "3b · Slow path", size=12, bold=True, anchor="middle")
    s.text(574, 274, "CoT + self_consist(k)", size=11, fill="#444444", anchor="middle")
    s.image("cot_draft.png", 534, 286, 80, 42, "#64B5F6")

    s.rect(464, 356, 220, 120, "#FCE8EC", "#E08090", rx=8)
    s.text(574, 384, "3c · Tool path", size=12, bold=True, anchor="middle")
    s.text(574, 410, "call_tool → brief → answer", size=11, fill="#444444", anchor="middle")
    s.image("retrieve.png", 534, 422, 80, 42, "#E08090")

    s.line(688, 286, 718, 286)

    # 4 Output
    s.rect(718, 96, 198, 380, "#E7F2E9", "#5A9A5A", rx=8)
    s.text(817, 128, "4 · Output", size=13, bold=True, anchor="middle")
    s.rect(738, 152, 158, 56, "#FFFFFF", "#5A9A5A", rx=6)
    s.text(817, 186, "Answer y", size=13, bold=True, anchor="middle")
    s.rect(738, 228, 158, 72, "#FFFFFF", "#B0B8C0", rx=6, dash=True)
    s.text(817, 258, "fuse drafts", size=12, bold=True, anchor="middle")
    s.text(817, 284, "if multi-source", size=11, fill="#555555", anchor="middle")
    s.rect(738, 320, 158, 56, "#FFF0F0", "#E08090", rx=6, dash=True)
    s.text(817, 354, "abstain (rare)", size=12, bold=True, fill="#C62828", anchor="middle")
    s.text(817, 410, "brake ≠ main skill", size=11, fill="#555555", anchor="middle")
    s.text(817, 440, "Method §1", size=11, fill="#555555", anchor="middle")

    # Right inset — GRPO + Tool Bank summary
    s.rect(952, 44, 432, 470, "#F7F7F7", "#C48B6A", rx=12, dash=True)
    s.text(972, 74, "(b) Novel · GRPO objective", size=14, bold=True)
    s.math(972, 110,
           [("R = α", False), ("R", False), ("acc", True), (" + ρ", False),
            ("R", False), ("route", True)],
           size=13)
    s.math(972, 140,
           [("+ γ", False), ("R", False), ("cal", True), (" − λ", False),
            ("R", False), ("cost", True)],
           size=13)
    s.rect(972, 162, 392, 100, "#FFFFFF", "#C48B6A", rx=8)
    s.text(988, 190, "acc  · correctness (largest α)", size=12, fill="#333333")
    s.text(988, 214, "route · right fast/slow/tool (large ρ)", size=12, fill="#333333")
    s.text(988, 238, "cal · u(x) vs error · cost · spare tools", size=12, fill="#333333")

    s.text(972, 296, "Tool Bank ❄ (external only)", size=13, bold=True)
    s.rect(972, 312, 120, 70, "#FFFFFF", "#5A9A5A", rx=6)
    s.text(1032, 342, "T1 Retr.", size=12, bold=True, anchor="middle")
    s.text(1032, 366, "top-m", size=11, fill="#555555", anchor="middle")
    s.rect(1108, 312, 120, 70, "#FFFFFF", "#5B7A9D", rx=6)
    s.text(1168, 342, "T2 Code", size=12, bold=True, anchor="middle")
    s.text(1168, 366, "sandbox", size=11, fill="#555555", anchor="middle")
    s.rect(1244, 312, 120, 70, "#FFFFFF", "#C48B6A", rx=6)
    s.text(1304, 342, "T3 Calc", size=12, bold=True, anchor="middle")
    s.text(1304, 366, "arith", size=11, fill="#555555", anchor="middle")

    s.rect(972, 402, 392, 90, "#FFF8EC", "#E0D2B8", rx=8)
    s.text(988, 430, "SFT (short): schema + route demos", size=12, bold=True)
    s.text(988, 456, "Then GRPO · abstain is rare brake", size=12, fill="#444444")
    s.text(988, 480, "No cloning retrieval scores", size=11, fill="#555555")

    # Bottom trajectory strip (thin)
    s.rect(16, 532, 1368, 226, "#F4F6F8", "#C8D0D8", rx=12)
    s.text(32, 560, "(c) Domain trajectories (write into Fig.1)", size=14, bold=True)

    s.rect(40, 580, 420, 150, "#EAF6EA", "#7AAA7A", rx=8)
    s.text(56, 610, "TriviaQA · easy", size=13, bold=True)
    s.math(56, 640, [("think", False), ("fast", True)], size=13, italic=False)
    s.text(56, 670, "low u → direct answer", size=12, fill="#444444")
    s.text(56, 698, "skip tools · keep fast share high", size=11, fill="#555555")

    s.rect(490, 580, 420, 150, "#E3F2FD", "#64B5F6", rx=8)
    s.text(506, 610, "GSM8K · medium", size=13, bold=True)
    s.math(506, 640, [("think", False), ("slow", True), (" + self_consist(3)", False)],
           size=13, italic=False)
    s.text(506, 670, "CoT drafts → majority vote", size=12, fill="#444444")
    s.text(506, 698, "k small · cost term active", size=11, fill="#555555")

    s.rect(940, 580, 420, 150, "#FCE8EC", "#E08090", rx=8)
    s.text(956, 610, "HotpotQA · hard", size=13, bold=True)
    s.math(956, 640, [("think", False), ("tool", True), (" · T1 two-hop", False)],
           size=13, italic=False)
    s.text(956, 670, "retrieve → fuse → answer", size=12, fill="#444444")
    s.text(956, 698, "beat always-CoT & always-retrieve", size=11, fill="#555555")

    return s


def run_one(builder, stem: str, label: str):
    sc = builder()
    svg = to_svg(sc)
    svg_p, png_p = export_svg_png(svg, stem)
    pptx_p = export_pptx(sc, stem, png_p, label)
    print(label)
    print(" ", svg_p.name, svg_p.stat().st_size)
    print(" ", png_p.name, png_p.stat().st_size if png_p.exists() else 0)
    print(" ", pptx_p.name, pptx_p.stat().st_size)
    return png_p


def main():
    missing = [n for n in ["query.png", "uncertainty.png", "cot_draft.png", "retrieve.png"]
               if not (CHIPS / n).exists()]
    if missing:
        print("MISSING chips:", missing, file=sys.stderr)
    run_one(build_style_a, "rot_styleA_atar", "Style A · atar-agent")
    run_one(build_style_b, "rot_styleB_rail", "Style B · network-rail")


if __name__ == "__main__":
    main()
