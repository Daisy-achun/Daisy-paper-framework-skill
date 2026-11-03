#!/usr/bin/env python3
"""ATAR Fig.1 — compositions/agent-loop × looks/agent-panel.

Faithful to Tan et al. Method §§3.1–3.4:
  Dual-Stream Forensic Reasoning + Forensics Curriculum (SFT → Forensic Scene RL).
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
W, H = 1480, 860
SLIDE_W_IN, SLIDE_H_IN = 13.333, 7.5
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
    <filter id="sh"><feDropShadow dx="0" dy="1.5" stdDeviation="1.6" flood-opacity="0.13"/></filter>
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
                        f'<tspan baseline-shift="sub" font-size="{svg_pt(max(9, e["size"]-3))}" '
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
                    f'  <rect x="{e["x"]-2}" y="{e["y"]-2}" width="{e["w"]+4}" height="{e["h"]+4}" '
                    f'rx="6" fill="#FFFFFF" stroke="{e["stroke"]}" stroke-width="1.3"/>'
                )
            parts.append(
                f'  <image href="{uri(e["name"])}" x="{e["x"]}" y="{e["y"]}" width="{e["w"]}" '
                f'height="{e["h"]}" preserveAspectRatio="xMidYMid slice"/>'
            )
        elif k == "line":
            mark = ' marker-end="url(#a)"' if e["arrow"] else ""
            parts.append(
                f'  <line x1="{e["x1"]}" y1="{e["y1"]}" x2="{e["x2"]}" y2="{e["y2"]}" '
                f'stroke="{e.get("color","#455A64")}" stroke-width="{e["sw"]}"{mark}/>'
            )
    parts.append("</svg>")
    return "\n".join(parts)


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
            tw = max(140, int(len(e["content"]) * e["size"] * 0.7 * PT_TO_SVG))
            xv = e["x"] - tw / 2 if e["anchor"] == "middle" else e["x"]
            yv = e["y"] - e["size"] * PT_TO_SVG - 2
            b = slide.shapes.add_textbox(X(xv), Y(yv), WW(tw), HH(e["size"] * PT_TO_SVG + 14))
            tf = b.text_frame; tf.word_wrap = False
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if e["anchor"] == "middle" else PP_ALIGN.LEFT
            r = p.add_run(); r.text = e["content"]
            style(r, e["size"], e["bold"], e["italic"], e["fill"])
        elif k == "math":
            tw = 480
            xv = e["x"] - tw / 2 if e["anchor"] == "middle" else e["x"]
            yv = e["y"] - e["size"] * PT_TO_SVG - 2
            b = slide.shapes.add_textbox(X(xv), Y(yv), WW(tw), HH(e["size"] * PT_TO_SVG + 18))
            tf = b.text_frame; tf.word_wrap = True
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if e["anchor"] == "middle" else PP_ALIGN.LEFT
            for t, is_sub in e["segs"]:
                r = p.add_run(); r.text = t
                style(r, max(8, e["size"] - 3) if is_sub else e["size"],
                      e["bold"], True if is_sub else e["italic"], e["fill"], is_sub)
        elif k == "image":
            path = asset(e["name"])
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

    # Title + legend
    s.text(24, 30, "Fig. 1. ATAR: Agentic Tool-Augmented Reasoning for Explainable Image Forgery Detection",
           size=17, bold=True)
    s.rect(1188, 10, 272, 38, "#FAFAFA", "#BDBDBD", rx=8, dash=True)
    s.text(1204, 34, "🔥 LoRA policy   ❄ tools / ViT", size=11, fill="#444444")

    # ════ (a) cream inference shell ════
    s.rect(16, 54, 1448, 470, "#FFF8E1", "#E0C86A", rx=14, sw=1.8)
    s.text(36, 80, "(a) Inference — Dual-Stream Forensic Reasoning", size=15, bold=True, fill="#5D4037")
    s.text(36, 102, "Input I → multi-turn loop → authenticity + regions + trajectory o (scientific evidence)",
           size=11, fill="#6D4C41")

    # Input
    s.rect(36, 118, 150, 168, "#FFFFFF", "#C9A227", rx=10)
    if asset("input.png"):
        s.image("input.png", 46, 128, 130, 110, stroke="#BDBDBD")
    s.text(111, 260, "Input I", size=13, bold=True, anchor="middle")
    s.text(111, 278, "① image", size=11, anchor="middle", fill="#666666")

    s.line(186, 200, 214, 200)

    # Policy
    s.rect(214, 118, 168, 168, "#FFF3E0", "#EF6C00", rx=10, sw=2.0)
    if asset("01_robot.png"):
        s.image("01_robot.png", 254, 126, 88, 88)
    elif asset("01_router_robot.png"):
        s.image("01_router_robot.png", 254, 126, 88, 88)
    s.text(298, 230, "Policy 🔥", size=13, bold=True, anchor="middle", fill="#BF360C")
    s.text(298, 250, "Qwen3-VL-8B", size=12, bold=True, anchor="middle", fill="#E65100")
    s.text(298, 270, "LoRA · ViT ❄", size=11, anchor="middle", fill="#6D4C41")

    s.line(382, 200, 410, 200)

    # Agent loop dashed
    s.rect(410, 112, 560, 180, "#FFFDE7", "#5B9BD5", rx=12, dash=True, sw=1.8)
    s.text(428, 136, "Forensic Reasoning Loop  ·  Think → Act → Observe", size=13, bold=True, fill="#1565C0")

    s.rect(428, 152, 150, 70, "#BBDEFB", "#1976D2", rx=10)
    s.text(503, 178, "Thinking", size=13, bold=True, anchor="middle", fill="#0D47A1")
    s.text(503, 200, "logical reason", size=11, anchor="middle", fill="#1565C0")

    s.line(578, 187, 600, 187)

    s.rect(600, 152, 168, 70, "#FFE0B2", "#EF6C00", rx=10, sw=2.0)
    s.text(684, 178, "Call Tool", size=13, bold=True, anchor="middle", fill="#BF360C")
    s.text(684, 200, "experimental", size=11, anchor="middle", fill="#E65100")

    s.line(768, 187, 790, 187)

    s.rect(790, 152, 156, 70, "#FFF59D", "#F9A825", rx=10)
    s.text(868, 178, "Observation", size=13, bold=True, anchor="middle", fill="#F57F17")
    s.text(868, 200, "evidence in", size=11, anchor="middle", fill="#795548")

    # action tags
    s.rect(428, 236, 120, 28, "#E3F2FD", "#64B5F6", rx=8)
    s.text(488, 255, "<grounding>", size=11, bold=True, anchor="middle", fill="#0D47A1")
    s.rect(560, 236, 120, 28, "#FFE0B2", "#FFB74D", rx=8)
    s.text(620, 255, "<tool_call>", size=11, bold=True, anchor="middle", fill="#E65100")
    s.rect(692, 236, 110, 28, "#C8E6C9", "#66BB6A", rx=8)
    s.text(747, 255, "<answer>", size=11, bold=True, anchor="middle", fill="#2E7D32")
    s.text(820, 255, "env returns next-turn input", size=11, fill="#555555")

    # connector Policy → example traj (fill left void)
    s.line(298, 286, 298, 304)

    # Example trajectory — fills empty cream under Input/Policy
    s.rect(36, 304, 360, 156, "#FFFFFF", "#C9A227", rx=10, dash=True, sw=1.6)
    s.text(50, 328, "② Example trajectory (multi-turn)", size=13, bold=True, fill="#5D4037")
    s.text(50, 350, "tiger crop → tools → forged", size=11, fill="#6D4C41")
    # turn chips
    s.rect(50, 366, 100, 78, "#E3F2FD", "#64B5F6", rx=8)
    s.text(100, 388, "T1 Think", size=11, bold=True, anchor="middle", fill="#0D47A1")
    s.text(100, 408, "<grounding>", size=10, bold=True, anchor="middle", fill="#1565C0")
    s.text(100, 428, "crop tiger", size=11, anchor="middle", fill="#333333")
    if asset("03_crop.png"):
        s.image("03_crop.png", 118, 372, 28, 28)
    s.line(150, 405, 168, 405)
    s.rect(168, 366, 100, 78, "#FFF3E0", "#EF6C00", rx=8)
    s.text(218, 388, "T2 Tool", size=11, bold=True, anchor="middle", fill="#E65100")
    s.text(218, 408, "jpeg_dq", size=11, bold=True, anchor="middle", fill="#BF360C")
    s.text(218, 428, "+ ghost", size=11, anchor="middle", fill="#333333")
    if asset("04_heatmap.png"):
        s.image("04_heatmap.png", 236, 372, 28, 28)
    s.line(268, 405, 286, 405)
    s.rect(286, 366, 96, 78, "#C8E6C9", "#66BB6A", rx=8)
    s.text(334, 398, "T3 Ans", size=11, bold=True, anchor="middle", fill="#2E7D32")
    s.text(334, 420, "forged", size=12, bold=True, anchor="middle", fill="#1B5E20")

    # Dual streams (③④) — shifted left under loop
    s.rect(410, 304, 270, 156, "#E8F5E9", "#66BB6A", rx=10)
    s.text(425, 328, "③ High-level Semantics", size=13, bold=True, fill="#2E7D32")
    s.text(425, 350, "physics / common-sense", size=11, fill="#388E3C")
    s.text(425, 376, "1 grounding → 2 crop", size=12, fill="#333333")
    s.text(425, 400, "3 semantic check", size=12, fill="#333333")
    s.text(425, 424, "4 observe / switch path", size=12, fill="#333333")
    if asset("crop_obs.png"):
        s.image("crop_obs.png", 598, 360, 66, 66, stroke="#81C784")

    s.rect(700, 304, 270, 156, "#FFF3E0", "#EF6C00", rx=10)
    s.text(715, 328, "④ Low-level Artifacts", size=13, bold=True, fill="#E65100")
    s.text(715, 350, "signal anomalies → tools", size=11, fill="#EF6C00")
    s.text(715, 376, "1 <tool_call> Ti ∈ T", size=12, fill="#333333")
    s.text(715, 400, "2 heatmap → 3 fuse o", size=12, fill="#333333")
    s.text(715, 424, "4 observe / switch path", size=12, fill="#333333")
    if asset("heat1.png"):
        s.image("heat1.png", 888, 360, 66, 66, stroke="#FFB74D")

    # Tool bank
    s.rect(990, 112, 452, 348, "#E3F2FD", "#1976D2", rx=12, sw=1.8)
    if asset("02_toolbox.png"):
        s.image("02_toolbox.png", 1004, 122, 52, 52)
    s.text(1068, 148, "Tool Bank  ❄  |T|=22 · 7 domains", size=13, bold=True, fill="#0D47A1")
    s.text(1008, 178, "unsupervised forensic tools · same-res heatmaps", size=11, fill="#1565C0")

    domains = [
        ("Compress (4)", "JPEG / ghost"),
        ("Noise (4)", "sensor / PRNU"),
        ("Freq. / Stat. (3)", "spectrum"),
        ("Struct. (3)", "inconsistency"),
        ("Copy-Move (1)", "duplication"),
        ("AI-Gen. (6)", "AIGC cues"),
        ("Found. Mod. (1)", "DINOv3 L4 + PCA"),
    ]
    y0 = 196
    for i, (title, sub) in enumerate(domains):
        yy = y0 + i * 34
        fill = "#FFCDD2" if i == 6 else "#FFFFFF"
        stroke = "#E57373" if i == 6 else "#90CAF9"
        s.rect(1008, yy, 416, 30, fill, stroke, rx=8)
        s.text(1022, yy + 20, title, size=12, bold=True, fill="#0D47A1" if i < 6 else "#C62828")
        s.text(1220, yy + 20, sub, size=11, fill="#555555")

    # Answer strip — full width under traj + dual paths
    s.rect(36, 472, 934, 40, "#C8E6C9", "#66BB6A", rx=10)
    s.text(52, 497, "⑤  <answer>   ŷ ∈ {auth, forged}  ·  {ê₁…êP} regions  ·  trajectory o  ·  traceable chain",
           size=12, bold=True, fill="#1B5E20")

    # ════ (b1) SFT ════
    s.rect(16, 540, 720, 300, "#E3F2FD", "#64B5F6", rx=12, dash=True, sw=1.6)
    s.text(36, 568, "(b1) Stage 1 · General Experience SFT", size=14, bold=True, fill="#0D47A1")
    s.text(36, 592, "Trajectory synthesis → LoRA on Qwen3-VL-8B (ViT frozen · projector open)",
           size=11, fill="#1565C0")

    steps = [
        ("1 Instance", "mask → box / type\nMLLM + SAM"),
        ("2 Tool eval", "ΔAUC · 22 tools\nfirst / best / Top-K"),
        ("3 Teacher", "235B guide\nhit / irr. / verify"),
        ("4 LoRA SFT", "gen tokens only\nformat + tags"),
    ]
    for i, (t, b) in enumerate(steps):
        x = 36 + i * 170
        s.rect(x, 612, 156, 120, "#FFFFFF", "#90CAF9", rx=10)
        s.rect(x + 8, 624, 140, 26, "#BBDEFB", "#42A5F5", rx=8)
        s.text(x + 78, 642, t, size=12, bold=True, anchor="middle", fill="#0D47A1")
        for j, line in enumerate(b.split("\n")):
            s.text(x + 14, 668 + j * 22, line, size=11, fill="#333333")
        if i < 3:
            s.line(x + 156, 672, x + 170, 672)

    s.text(36, 760, "Forensics Curriculum · learn multi-turn tags; tool picking deferred to RL",
           size=11, fill="#455A64")
    s.text(36, 784, "loss on model tokens only · observations excluded", size=11, fill="#666666")

    # ════ (b2) RL ════
    s.rect(752, 540, 712, 300, "#EDE7F6", "#9575CD", rx=12, dash=True, sw=1.6)
    s.text(772, 568, "(b2) Stage 2 · Forensic Scene RL (GRPO)", size=14, bold=True, fill="#4527A0")
    s.text(772, 592, "Tool Prior Curriculum + Structured Evidence Reward", size=11, fill="#5E35B1")

    s.rect(772, 612, 320, 120, "#FFFFFF", "#B39DDB", rx=10)
    s.text(788, 638, "λ tool prior (low-level only)", size=12, bold=True, fill="#4527A0")
    s.text(788, 664, "≥0.7 Top-K · mid 2nd-tier · <0.3 self", size=11, fill="#333333")
    s.text(788, 688, "silent replace + re-tokenize", size=11, fill="#333333")
    s.text(788, 712, "high-level path bypasses curriculum", size=11, fill="#666666")

    s.rect(1110, 612, 330, 120, "#FFF8E1", "#E0C86A", rx=10, sw=1.8)
    if asset("07_reward.png"):
        s.image("07_reward.png", 1122, 622, 44, 44)
    s.math(1180, 648, [("r", False), (" = ", False), ("w", False), ("1", True),
                       (" r", False), ("1", True), ("+", False), ("…", False),
                       ("+", False), ("w", False), ("4", True), (" r", False), ("fmt", True)],
           size=13, fill="#5D4037")
    s.text(1122, 682, "r₁ class · r₂ localize F1", size=11, fill="#333333")
    s.text(1122, 704, "r₃ strat/evid/consist · r_fmt tags", size=11, fill="#333333")

    s.rect(772, 748, 668, 70, "#FFFFFF", "#B39DDB", rx=10)
    s.text(788, 776, "GRPO · G group samples · ToolAcc 41.8% → 72.0%", size=12, bold=True, fill="#4527A0")
    s.text(788, 800, "asymmetric clip · KL to π_ref · decay λ over training", size=11, fill="#555555")

    return s


def main():
    stem = "atar_framework"
    sc = build()
    svg = to_svg(sc)
    svg_p, png_p = export_svg_png(svg, stem)
    pptx_p = export_pptx(sc, stem, png_p)
    print("SVG", svg_p.stat().st_size)
    print("PNG", png_p.stat().st_size if png_p.exists() else 0)
    print("PPTX", pptx_p.stat().st_size)


if __name__ == "__main__":
    main()
