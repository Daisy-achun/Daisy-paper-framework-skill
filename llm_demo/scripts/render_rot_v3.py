#!/usr/bin/env python3
"""RoT Fig.1 v3 — white bg, no overlap, numbered flowchart, tight agent-panel."""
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

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "figures"
ICONS = OUT / "icons"
CHIPS = OUT / "chips"
W, H = 1500, 860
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

    def step_badge(self, x, y, n, fill="#37474F"):
        label = str(n)
        bw = 34 if len(label) <= 1 else 48
        self.rect(x, y, bw, 34, fill, fill, rx=17, sw=0)
        self.text(x + bw / 2, y + 23, label, size=12, bold=True, fill="#FFFFFF", anchor="middle")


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
            filt = ' filter="url(#sh)"' if e["w"] >= 120 and e["fill"] not in ("#FFFFFF", "#FFF8E1") else ""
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
            tw = 460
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
    s = Scene()

    s.text(24, 28, "Fig. 1. Router-of-Thoughts (RoT): Confidence-gated fast / slow / tool reasoning",
           size=17, bold=True)
    s.text(24, 48, "compositions/atar-agent  ×  looks/agent-panel", size=11, fill="#666666")
    s.rect(1188, 12, 288, 36, "#FFFFFF", "#B0BEC5", rx=8, dash=True)
    s.text(1204, 34, "🔥 LoRA Router   ❄ frozen tools", size=11, fill="#455A64")

    # Inference shell — cream fill ok (look), white page bg
    s.rect(20, 58, 1148, 500, "#FFFDE7", "#E0C86A", rx=14, sw=1.8)
    s.step_badge(36, 72, "A", "#F9A825")
    s.text(82, 94, "Inference flow · estimate → route → execute → consolidate",
           size=14, bold=True, fill="#5D4037")

    # Row 1: Query → u(x) → Agent loop steps
    y = 118
    s.rect(40, y, 120, 150, "#FFFFFF", "#BCAAA4", rx=10)
    s.image("06_query_bubble.png", 54, y + 16, 92, 78)
    s.text(100, y + 112, "① Query x", size=12, bold=True, anchor="middle", fill="#5D4037")
    s.text(100, y + 136, "user question", size=11, anchor="middle", fill="#795548")

    s.line(160, y + 75, 186, y + 75)

    s.rect(186, y, 140, 150, "#FFFFFF", "#C9A227", rx=10)
    s.image("02_uncertainty_gauge.png", 208, y + 12, 96, 72)
    s.math(256, y + 108, [("②  u", False), ("(x)", False)], size=13, bold=True, anchor="middle", fill="#5D4037")
    s.text(256, y + 136, "uncertainty", size=11, anchor="middle", fill="#6D4C41")

    s.line(326, y + 75, 352, y + 75)

    # Agent loop container
    s.rect(352, y, 520, 150, "#FFFFFF", "#64B5F6", rx=10, dash=True, sw=1.8)
    s.text(372, y + 22, "③ Agent loop", size=12, bold=True, fill="#1565C0")
    s.image("01_router_robot.png", 820, y + 10, 42, 42)

    # Think → Route → Execute inside loop, spaced
    s.rect(372, y + 40, 130, 88, "#BBDEFB", "#1976D2", rx=8)
    s.text(437, y + 72, "Thinking", size=13, bold=True, anchor="middle", fill="#0D47A1")
    s.text(437, y + 98, "route plan", size=11, anchor="middle", fill="#1565C0")

    s.line(502, y + 84, 526, y + 84)

    s.rect(526, y + 40, 140, 88, "#FFE0B2", "#EF6C00", rx=8, sw=2.0)
    s.text(596, y + 68, "Route 🔥", size=13, bold=True, anchor="middle", fill="#BF360C")
    s.text(596, y + 94, "fast/slow/tool", size=11, anchor="middle", fill="#E65100")

    s.line(666, y + 84, 690, y + 84)

    s.rect(690, y + 40, 120, 88, "#FFCDD2", "#C62828", rx=8)
    s.text(750, y + 72, "Execute", size=13, bold=True, anchor="middle", fill="#B71C1C")
    s.text(750, y + 98, "path acts", size=11, anchor="middle", fill="#C62828")

    s.line(872, y + 75, 898, y + 75)

    # Consolidate
    s.rect(898, y, 250, 150, "#FFF59D", "#F9A825", rx=10)
    s.text(1023, y + 36, "④ Consolidate", size=13, bold=True, anchor="middle", fill="#F57F17")
    s.text(1023, y + 68, "fuse drafts", size=12, anchor="middle", fill="#5D4037")
    s.text(1023, y + 96, "abstain only on conflict", size=11, anchor="middle", fill="#6D4C41")
    s.text(1023, y + 128, "Qwen2.5-7B + LoRA", size=11, bold=True, anchor="middle", fill="#5D4037")

    # Path pills — BELOW loop, clear of other text
    s.text(40, 292, "Route choices", size=12, bold=True, fill="#5D4037")
    s.rect(160, 274, 90, 28, "#C8E6C9", "#66BB6A", rx=14)
    s.text(205, 293, "fast", size=12, bold=True, anchor="middle", fill="#2E7D32")
    s.rect(262, 274, 90, 28, "#BBDEFB", "#42A5F5", rx=14)
    s.text(307, 293, "slow", size=12, bold=True, anchor="middle", fill="#1565C0")
    s.rect(364, 274, 90, 28, "#FFCDD2", "#EF5350", rx=14)
    s.text(409, 293, "tool", size=12, bold=True, anchor="middle", fill="#C62828")

    # Trajectories — three equal cards, no icon overlap
    s.text(40, 328, "⑤ Example trajectories", size=13, bold=True, fill="#5D4037")

    # fast card
    s.rect(40, 344, 350, 190, "#FFFFFF", "#81C784", rx=10)
    s.rect(52, 358, 78, 24, "#C8E6C9", "#66BB6A", rx=6)
    s.text(91, 375, "fast", size=12, bold=True, anchor="middle", fill="#2E7D32")
    s.text(144, 375, "TriviaQA · low u", size=12, bold=True, fill="#2E7D32")
    s.text(52, 412, "think_fast → short decode", size=12, fill="#333333")
    s.text(52, 440, "skip tools · skip long CoT", size=12, fill="#555555")
    s.text(52, 468, "→ final answer JSON", size=12, bold=True, fill="#1B5E20")
    s.text(52, 500, "<Think> low u </Think>", size=11, fill="#666666")

    # slow
    s.rect(410, 344, 350, 190, "#FFFFFF", "#64B5F6", rx=10)
    s.rect(422, 358, 78, 24, "#BBDEFB", "#42A5F5", rx=6)
    s.text(461, 375, "slow", size=12, bold=True, anchor="middle", fill="#1565C0")
    s.text(514, 375, "GSM8K · mid u", size=12, bold=True, fill="#1565C0")
    s.text(422, 412, "think_slow → CoT", size=12, fill="#333333")
    s.text(422, 440, "self_consist(k=3) → vote", size=12, fill="#555555")
    s.text(422, 468, "→ fused answer", size=12, bold=True, fill="#0D47A1")
    s.text(422, 500, "<Think> mid u </Think>", size=11, fill="#666666")

    # tool
    s.rect(780, 344, 368, 190, "#FFFFFF", "#EF9A9A", rx=10)
    s.rect(792, 358, 78, 24, "#FFCDD2", "#EF5350", rx=6)
    s.text(831, 375, "tool", size=12, bold=True, anchor="middle", fill="#C62828")
    s.text(884, 375, "HotpotQA · high u", size=12, bold=True, fill="#C62828")
    s.text(792, 412, "think_tool → T1 retrieve", size=12, fill="#333333")
    s.text(792, 440, "2 hops → fuse briefs", size=12, fill="#555555")
    s.text(792, 468, "→ answer (+ evidence)", size=12, bold=True, fill="#B71C1C")
    s.image("03_retriever.png", 1050, 430, 70, 70)

    # Tools panel — icon left column, text right (no overlap)
    s.rect(1184, 58, 296, 500, "#E3F2FD", "#1976D2", rx=14, sw=1.8)
    s.text(1332, 88, "Tools ❄", size=15, bold=True, anchor="middle", fill="#0D47A1")
    s.text(1332, 112, "external · not in weights", size=11, anchor="middle", fill="#1565C0")

    tools = [
        (128, "03_retriever.png", "T1 Retriever", "top-m passages", "→ evidence brief"),
        (248, "04_code_sandbox.png", "T2 Code Sandbox", "short Python", "→ stdout brief"),
        (368, "05_calculator.png", "T3 Calculator", "exact arithmetic", "→ numeric brief"),
    ]
    for top, icon, title, l1, l2 in tools:
        s.rect(1200, top, 264, 100, "#FFFFFF", "#64B5F6", rx=10)
        s.image(icon, 1212, top + 18, 64, 64)
        # text starts at x=1290 — clear of 64px icon
        s.text(1290, top + 36, title, size=13, bold=True, fill="#0D47A1")
        s.text(1290, top + 60, l1, size=12, fill="#455A64")
        s.text(1290, top + 84, l2, size=12, fill="#455A64")

    s.rect(1200, 488, 264, 48, "#FFF8E1", "#FFB74D", rx=8)
    s.text(1332, 518, "token: Text · Tool · Chip", size=12, bold=True, anchor="middle", fill="#E65100")

    # Training — Stage 1 / 2 with connector
    s.line(750, 558, 750, 582, sw=2.0)

    s.rect(20, 582, 720, 258, "#E3F2FD", "#64B5F6", rx=14, sw=1.6)
    s.step_badge(36, 598, "B1", "#1565C0")
    s.text(90, 620, "Train Stage 1 · Protocol SFT", size=14, bold=True, fill="#0D47A1")
    s.image("01_router_robot.png", 660, 598, 60, 60)
    s.text(40, 656, "Teach JSON: think_* · call_tool · self_consist · fuse · abstain", size=12, fill="#333333")
    s.text(40, 684, "Demos: low→fast · mid→slow · high/gap→tool  (+ few abstain)", size=12, fill="#333333")
    s.text(40, 712, "No cloning retrieval scores as labels", size=12, fill="#555555")
    s.rect(40, 736, 680, 80, "#FFFFFF", "#90CAF9", rx=10)
    s.text(56, 766, "Freeze backbone · train LoRA Router 🔥", size=13, bold=True, fill="#1565C0")
    s.text(56, 796, "Teacher–student protocol only (short)", size=12, fill="#455A64")

    s.rect(760, 582, 720, 258, "#EDE7F6", "#9575CD", rx=14, sw=1.6)
    s.step_badge(776, 598, "B2", "#6A1B9A")
    s.text(830, 620, "Train Stage 2 · Route RL (GRPO)", size=14, bold=True, fill="#6A1B9A")
    s.image("07_reward.png", 1400, 596, 60, 60)
    s.math(780, 660, [
        ("R", False), ("=α", False), ("R", False), ("acc", True),
        ("+ρ", False), ("R", False), ("route", True),
        ("+γ", False), ("R", False), ("cal", True),
        ("−λ", False), ("R", False), ("cost", True),
    ], size=13, fill="#4A148C")
    s.text(780, 696, "α largest · ρ large · γ mid · λ small", size=12, fill="#4527A0")
    s.text(780, 724, "Penalize path collapse · keep estimate→route→execute→answer", size=12, fill="#555555")
    s.rect(780, 748, 680, 68, "#FFFFFF", "#B39DDB", rx=10)
    s.text(796, 776, "abstain rare · curriculum prior over fast / slow / tool", size=12, fill="#4527A0")
    s.text(796, 802, "Reward structured evidence on tool paths", size=12, fill="#555555")

    return s


def main():
    sc = build()
    stem = "rot_framework"
    svg = to_svg(sc)
    svg_p, png_p = export_svg_png(svg, stem)
    pptx_p = export_pptx(sc, stem, png_p if png_p.exists() else None)
    print("SVG", svg_p.stat().st_size)
    print("PNG", png_p.stat().st_size if png_p.exists() else 0)
    print("PPTX", pptx_p.stat().st_size)


if __name__ == "__main__":
    main()
