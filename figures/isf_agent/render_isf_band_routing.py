#!/usr/bin/env python3
"""Band-Routing Tool-Aware Forensics Agent (Daisy deepfake-detection-agent v2.0).

Source of truth: docs/paper_method_v2.0.md
Style: compositions/atar-agent × looks/agent-panel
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
W, H = 1560, 880
SLIDE_W_IN = 13.333
PT_TO_SVG = W / (SLIDE_W_IN * 72)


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
    <filter id="sh"><feDropShadow dx="0" dy="1" stdDeviation="1.1" flood-opacity="0.11"/></filter>
    <style>.t{font-family:Helvetica,Arial,sans-serif}.tb{font-weight:700}.tm{font-style:italic}</style>
  </defs>''',
        f'  <rect width="{W}" height="{H}" fill="#FFFFFF"/>',
    ]
    for e in sc.els:
        k = e["kind"]
        if k == "rect":
            dash = ' stroke-dasharray="6 4"' if e["dash"] else ""
            filt = ' filter="url(#sh)"' if e["w"] >= 100 and e["fill"] not in ("#FFFFFF", "#FFFDE7") else ""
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
            tw = 520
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

    s.text(24, 28, "Fig. 1. Band-Routing Tool-Aware Forensics Agent (deepfake-detection-agent v2.0)",
           size=16, bold=True)
    s.text(24, 50, "Daisy-achun/deepfake-detection-agent  ·  atar-agent × agent-panel  ·  Qwen2.5-VL + LoRA",
           size=11, fill="#666666")
    s.rect(1240, 12, 296, 38, "#FFFFFF", "#90A4AE", rx=8, dash=True)
    s.text(1256, 36, "🔥 LoRA policy   ❄ frozen tools", size=11, fill="#455A64")

    # ════ Inference cream panel ════
    s.rect(18, 62, 1188, 500, "#FFFDE7", "#E0C86A", rx=14, sw=1.8)
    s.badge(34, 76, "A", "#F9A825")
    s.text(94, 98, "Inference · candidates → route → execute → decide", size=14, bold=True, fill="#5D4037")

    y = 120
    # Step1 input
    s.rect(36, y, 130, 150, "#FFFFFF", "#BCAAA4", rx=10)
    s.image("08_input.png", 49, y + 14, 104, 88)
    s.text(101, y + 122, "① Image x", size=12, bold=True, anchor="middle", fill="#5D4037")
    s.text(101, y + 144, "AIGC / photo", size=11, anchor="middle", fill="#795548")

    s.line(166, y + 75, 188, y + 75)

    # Step2 priors + candidates
    s.rect(188, y, 250, 150, "#FFFFFF", "#64B5F6", rx=10, dash=True)
    s.text(313, y + 22, "② Band candidates", size=12, bold=True, anchor="middle", fill="#1565C0")
    s.image("09_semantic.png", 204, y + 36, 56, 56)
    s.image("10_forensic.png", 272, y + 36, 56, 56)
    s.text(204, y + 108, "G(x) semantic", size=11, fill="#1565C0")
    s.text(204, y + 130, "D(x) forensic", size=11, fill="#2E7D32")
    s.rect(360, y + 40, 64, 28, "#BBDEFB", "#1976D2", rx=8)
    s.text(392, y + 59, "High-K", size=11, bold=True, anchor="middle", fill="#0D47A1")
    s.rect(360, y + 80, 64, 28, "#FFE0B2", "#EF6C00", rx=8)
    s.text(392, y + 99, "Low-K", size=11, bold=True, anchor="middle", fill="#E65100")
    s.text(313, y + 144, "not forced yet", size=11, anchor="middle", fill="#78909C")

    s.line(438, y + 75, 460, y + 75)

    # Step3 Policy agent
    s.rect(460, y, 360, 150, "#EDE7F6", "#9575CD", rx=10, sw=1.8)
    s.image("01_router_robot.png", 476, y + 20, 70, 70)
    s.text(640, y + 28, "③ Policy Agent 🔥", size=13, bold=True, fill="#6A1B9A")
    s.text(560, y + 56, "Qwen2.5-VL + LoRA", size=12, fill="#4527A0")
    s.text(560, y + 84, "Step A: go_high | go_low | go_both", size=12, bold=True, fill="#4A148C")
    s.text(560, y + 112, "Step B: call_tool / fuse / reject", size=12, bold=True, fill="#4A148C")
    s.text(560, y + 138, "domain-adaptive band routing", size=11, fill="#7E57C2")

    s.line(820, y + 75, 842, y + 75)

    # Step4 execute paths
    s.rect(842, y, 340, 150, "#FFFFFF", "#26A69A", rx=10, dash=True)
    s.text(1012, y + 24, "④ Execute selected path", size=12, bold=True, anchor="middle", fill="#00695C")
    s.rect(858, y + 42, 96, 88, "#BBDEFB", "#1976D2", rx=8)
    s.text(906, y + 70, "HIGH", size=12, bold=True, anchor="middle", fill="#0D47A1")
    s.text(906, y + 96, "VLM+boxes", size=11, anchor="middle", fill="#1565C0")
    s.text(906, y + 118, "score_high", size=11, bold=True, anchor="middle", fill="#0D47A1")
    s.rect(964, y + 42, 96, 88, "#FFE0B2", "#EF6C00", rx=8)
    s.text(1012, y + 70, "LOW", size=12, bold=True, anchor="middle", fill="#E65100")
    s.text(1012, y + 96, "Tool Bank", size=11, anchor="middle", fill="#EF6C00")
    s.text(1012, y + 118, "score_low", size=11, bold=True, anchor="middle", fill="#E65100")
    s.rect(1070, y + 42, 96, 88, "#B2DFDB", "#00897B", rx=8)
    s.text(1118, y + 70, "BOTH", size=12, bold=True, anchor="middle", fill="#00695C")
    s.text(1118, y + 96, "then fuse", size=11, anchor="middle", fill="#00796B")
    s.text(1118, y + 118, "/ reject", size=11, bold=True, anchor="middle", fill="#00695C")

    # trajectories
    s.text(36, 292, "⑤ Example trajectories (domain-adaptive)", size=13, bold=True, fill="#5D4037")

    s.rect(36, 310, 370, 220, "#FFFFFF", "#64B5F6", rx=10)
    s.rect(50, 324, 100, 26, "#C8E6C9", "#66BB6A", rx=8)
    s.text(100, 342, "go_high", size=12, bold=True, anchor="middle", fill="#2E7D32")
    s.text(164, 342, "GenImage / easy AIGC", size=12, bold=True, fill="#1565C0")
    s.text(50, 380, "High Top-K → VLM judge", size=12, fill="#333")
    s.text(50, 408, "skip low expert (avoid harm)", size=12, fill="#555")
    s.text(50, 436, "→ fake_score + path log", size=12, bold=True, fill="#0D47A1")
    s.text(50, 470, "R_route rewards high-band here", size=11, fill="#666")
    s.text(50, 500, "AUROC high ≫ low (evidence)", size=11, fill="#78909C")

    s.rect(422, 310, 370, 220, "#FFFFFF", "#EF9A9A", rx=10)
    s.rect(436, 324, 100, 26, "#FFE0B2", "#EF6C00", rx=8)
    s.text(486, 342, "go_low", size=12, bold=True, anchor="middle", fill="#E65100")
    s.text(550, 342, "Chameleon / hard set", size=12, bold=True, fill="#C62828")
    s.text(436, 380, "call_tool(T1 expert_low)", size=12, fill="#333")
    s.text(436, 408, "reject bad high-first habit", size=12, fill="#555")
    s.text(436, 436, "→ beat pure expert_low*", size=12, bold=True, fill="#B71C1C")
    s.text(436, 470, "*target of T1 success criterion", size=11, fill="#666")
    s.text(436, 500, "low / expert_low strongest band", size=11, fill="#78909C")

    s.rect(808, 310, 370, 220, "#FFFFFF", "#26A69A", rx=10)
    s.rect(822, 324, 100, 26, "#B2DFDB", "#00897B", rx=8)
    s.text(872, 342, "go_both", size=12, bold=True, anchor="middle", fill="#00695C")
    s.text(936, 342, "uncertain / conflict", size=12, bold=True, fill="#00695C")
    s.text(822, 380, "run HIGH + LOW then fuse", size=12, fill="#333")
    s.text(822, 408, "or reject flipped expert", size=12, fill="#555")
    s.text(822, 436, "→ robust decision", size=12, bold=True, fill="#00695C")
    s.text(822, 470, "shuffle/flip tests R_reject", size=11, fill="#666")
    s.text(822, 500, "cost term limits over-calling", size=11, fill="#78909C")

    # ════ Tool Bank float ════
    s.rect(1224, 62, 316, 500, "#E3F2FD", "#1976D2", rx=14, sw=1.8)
    s.text(1382, 92, "Tool Bank ❄", size=15, bold=True, anchor="middle", fill="#0D47A1")
    s.text(1382, 116, "external · not in weights", size=11, anchor="middle", fill="#1565C0")

    tools = [
        (140, "T1 Low-band logistic", "patches → score_low"),
        (230, "T2 High-band clues", "region stats brief"),
        (320, "T3 ELA / highpass", "artifact map brief"),
        (410, "T4 Band re-query", "re-fetch High/Low-K"),
    ]
    for top, title, sub in tools:
        s.rect(1240, top, 284, 72, "#FFFFFF", "#64B5F6", rx=10)
        s.text(1256, top + 30, title, size=13, bold=True, fill="#0D47A1")
        s.text(1256, top + 54, sub, size=12, fill="#455A64")

    s.rect(1240, 500, 284, 42, "#FFF8E1", "#FFB74D", rx=8)
    s.text(1382, 526, "call / fuse / reject", size=12, bold=True, anchor="middle", fill="#E65100")

    # connector to training
    s.line(780, 562, 780, 586, sw=2.4)

    # ════ Training ════
    s.rect(18, 586, 760, 274, "#E3F2FD", "#64B5F6", rx=14, sw=1.6)
    s.badge(34, 600, "B1", "#1565C0")
    s.text(96, 622, "Train Stage 1 · Protocol SFT", size=14, bold=True, fill="#0D47A1")
    s.image("01_router_robot.png", 700, 600, 56, 56)
    s.text(40, 658, "Teach JSON: go_* · call_tool · fuse · reject", size=12, fill="#333")
    s.text(40, 686, "Demos: easy→go_high · hard→go_low · bad expert→reject", size=12, fill="#333")
    s.text(40, 714, "No cloning score_low as final labels", size=12, fill="#555")
    s.rect(40, 740, 710, 96, "#FFFFFF", "#90CAF9", rx=10)
    s.text(56, 772, "Freeze backbone · LoRA on Policy Agent 🔥", size=13, bold=True, fill="#1565C0")
    s.text(56, 802, "v1.0 high-first dual-band kept as baseline only", size=12, fill="#455A64")

    s.rect(798, 586, 742, 274, "#EDE7F6", "#9575CD", rx=14, sw=1.6)
    s.badge(814, 600, "B2", "#6A1B9A")
    s.text(876, 622, "Train Stage 2 · Band-Routing GRPO", size=14, bold=True, fill="#6A1B9A")
    s.image("07_reward.png", 1460, 598, 56, 56)
    s.math(820, 662, [
        ("R", False), ("=α", False), ("R", False), ("task", True),
        ("+ρ", False), ("R", False), ("route", True),
        ("+β", False), ("R", False), ("reject", True),
        ("−λ", False), ("R", False), ("cost", True),
    ], size=13, fill="#4A148C")
    s.text(820, 698, "task: Real/Fake  ·  route: domain path  ·  reject: bad expert  ·  cost: calls",
           size=12, fill="#4527A0")
    s.rect(820, 724, 696, 110, "#FFFFFF", "#B39DDB", rx=10)
    s.text(836, 756, "Success targets (paper T1–T4)", size=12, bold=True, fill="#6A1B9A")
    s.text(836, 784, "Chameleon: policy > expert_low   ·   GenImage: keep go_high rate", size=12, fill="#4527A0")
    s.text(836, 812, "Path distrib. differs by domain   ·   shuffle/flip → reject holds", size=12, fill="#555")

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
