#!/usr/bin/env python3
"""RoT Fig.1 — compositions/atar-agent × looks/agent-panel (with matted icons)."""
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
OUT.mkdir(parents=True, exist_ok=True)
W, H = 1480, 860
SLIDE_W_IN, SLIDE_H_IN = 13.333, 7.5
# Layout font sizes are print points; convert for SVG so PNG≈PPT
PT_TO_SVG = W / (SLIDE_W_IN * 72)  # ≈1.542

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
            filt = ' filter="url(#sh)"' if e["w"] >= 140 else ""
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
        # size is already print pt — must NOT treat SVG px as pt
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
            tw = max(120, int(len(e["content"]) * e["size"] * 0.72 * PT_TO_SVG))
            xv = e["x"] - tw / 2 if e["anchor"] == "middle" else e["x"]
            yv = e["y"] - e["size"] * PT_TO_SVG - 2
            b = slide.shapes.add_textbox(X(xv), Y(yv), WW(tw), HH(e["size"] * PT_TO_SVG + 14))
            tf = b.text_frame; tf.word_wrap = False
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if e["anchor"] == "middle" else PP_ALIGN.LEFT
            r = p.add_run(); r.text = e["content"]
            style(r, e["size"], e["bold"], e["italic"], e["fill"])
        elif k == "math":
            tw = 420
            xv = e["x"] - tw / 2 if e["anchor"] == "middle" else e["x"]
            yv = e["y"] - e["size"] * PT_TO_SVG - 2
            b = slide.shapes.add_textbox(X(xv), Y(yv), WW(tw), HH(e["size"] * PT_TO_SVG + 16))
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

    # Title
    s.text(24, 28, "Fig. 1. Router-of-Thoughts (RoT): Confidence-gated fast / slow / tool reasoning",
           size=18, bold=True)
    s.text(24, 50, "compositions/atar-agent  ×  looks/agent-panel   ·   icons: green-screen → 抠图",
           size=12, fill="#666666")
    s.rect(1180, 12, 276, 40, "#FAFAFA", "#BDBDBD", rx=8, dash=True)
    s.text(1198, 36, "🔥 LoRA Router   ❄ frozen tools", size=12, fill="#444444")

    # ════ Cream inference shell ════
    s.rect(16, 62, 1140, 500, "#FFF8E1", "#E0C86A", rx=14, sw=1.8)
    s.text(36, 90, "Inference — estimate u(x), then Think → Route → Execute → Consolidate",
           size=15, bold=True, fill="#5D4037")

    # Query
    s.image("06_query_bubble.png", 40, 112, 78, 78)
    s.text(79, 208, "Query x", size=13, bold=True, anchor="middle")

    s.line(126, 150, 156, 150)

    # Uncertainty
    s.rect(156, 112, 150, 120, "#FFFDE7", "#C9A227", rx=10)
    s.image("02_uncertainty_gauge.png", 186, 118, 90, 70)
    s.math(231, 206, [("u", False), ("(x)", False)], size=14, anchor="middle", fill="#5D4037")
    s.text(231, 226, "uncertainty", size=11, anchor="middle", fill="#6D4C41")

    s.line(306, 160, 336, 160)

    # Agent loop dashed
    s.rect(336, 108, 520, 230, "#FFFDE7", "#5B9BD5", rx=12, dash=True, sw=1.8)
    s.text(356, 132, "Agent loop", size=13, bold=True, fill="#1565C0")
    s.image("01_router_robot.png", 780, 118, 64, 64)

    # Think
    s.rect(356, 152, 140, 78, "#BBDEFB", "#1976D2", rx=10)
    s.text(426, 182, "Thinking", size=14, bold=True, anchor="middle", fill="#0D47A1")
    s.text(426, 206, "route plan", size=12, anchor="middle", fill="#1565C0")

    s.line(496, 191, 524, 191)

    # Route — peach hero
    s.rect(524, 152, 150, 78, "#FFE0B2", "#EF6C00", rx=10, sw=2.0)
    s.text(599, 178, "Route 🔥", size=14, bold=True, anchor="middle", fill="#BF360C")
    s.text(599, 202, "fast / slow / tool", size=12, anchor="middle", fill="#E65100")

    s.line(674, 191, 702, 191)

    # Execute
    s.rect(702, 152, 130, 78, "#FFCDD2", "#C62828", rx=10)
    s.text(767, 182, "Execute", size=14, bold=True, anchor="middle", fill="#B71C1C")
    s.text(767, 206, "path actions", size=12, anchor="middle", fill="#C62828")

    # Observe / consolidate
    s.rect(420, 250, 300, 64, "#FFF59D", "#F9A825", rx=10)
    s.text(570, 276, "Observation / Consolidate", size=13, bold=True, anchor="middle", fill="#F57F17")
    s.text(570, 300, "fuse drafts · abstain only on conflict", size=11, anchor="middle", fill="#795548")

    # Path pills
    s.rect(356, 292, 88, 28, "#C8E6C9", "#66BB6A", rx=14)
    s.text(400, 311, "fast", size=12, bold=True, anchor="middle", fill="#2E7D32")
    s.rect(456, 292, 88, 28, "#BBDEFB", "#42A5F5", rx=14)
    s.text(500, 311, "slow", size=12, bold=True, anchor="middle", fill="#1565C0")
    s.rect(556, 292, 88, 28, "#FFCDD2", "#EF5350", rx=14)
    s.text(600, 311, "tool", size=12, bold=True, anchor="middle", fill="#C62828")
    s.text(720, 311, "Policy = Qwen2.5-7B + LoRA", size=11, fill="#5D4037")

    # Trajectory timeline
    s.text(36, 360, "Example trajectories", size=13, bold=True, fill="#5D4037")
    # fast
    s.rect(36, 376, 350, 160, "#FFFFFF", "#C9A227", rx=10, dash=True)
    s.rect(48, 390, 70, 24, "#BBDEFB", "#1976D2", rx=6)
    s.text(83, 407, "<Think>", size=11, bold=True, anchor="middle", fill="#0D47A1")
    s.text(130, 407, "low u → think_fast", size=12, fill="#333333")
    s.text(48, 440, "TriviaQA easy", size=13, bold=True, fill="#2E7D32")
    s.text(48, 468, "short decode → final answer", size=12, fill="#555555")
    s.text(48, 496, "skip tools · skip long CoT", size=12, fill="#555555")
    s.rect(48, 512, 120, 16, "#C8E6C9", "#66BB6A", rx=4)
    s.text(108, 524, "answer JSON", size=11, bold=True, anchor="middle", fill="#1B5E20")

    # slow
    s.rect(402, 376, 350, 160, "#FFFFFF", "#C9A227", rx=10, dash=True)
    s.rect(414, 390, 70, 24, "#BBDEFB", "#1976D2", rx=6)
    s.text(449, 407, "<Think>", size=11, bold=True, anchor="middle", fill="#0D47A1")
    s.text(496, 407, "mid u → think_slow", size=12, fill="#333333")
    s.text(414, 440, "GSM8K mid", size=13, bold=True, fill="#1565C0")
    s.text(414, 468, "CoT + self_consist(k=3)", size=12, fill="#555555")
    s.text(414, 496, "vote drafts → answer", size=12, fill="#555555")
    if asset("cot_draft.png"):
        s.image("cot_draft.png", 620, 450, 100, 60, stroke="#90CAF9")

    # tool
    s.rect(768, 376, 360, 160, "#FFFFFF", "#C9A227", rx=10, dash=True)
    s.rect(780, 390, 88, 24, "#FFCDD2", "#C62828", rx=6)
    s.text(824, 407, "<tool_call>", size=11, bold=True, anchor="middle", fill="#B71C1C")
    s.text(880, 407, "high u → think_tool", size=12, fill="#333333")
    s.text(780, 440, "HotpotQA hard", size=13, bold=True, fill="#C62828")
    s.text(780, 468, "T1 retrieve (2 hops) → fuse", size=12, fill="#555555")
    s.text(780, 496, "evidence brief → answer", size=12, fill="#555555")
    s.image("03_retriever.png", 1020, 448, 70, 70)

    # ════ Tools float panel ════
    s.rect(1172, 62, 288, 500, "#E3F2FD", "#1976D2", rx=14, sw=1.8)
    s.text(1316, 96, "Tools ❄", size=15, bold=True, anchor="middle", fill="#0D47A1")
    s.text(1316, 118, "external · not in weights", size=11, anchor="middle", fill="#1565C0")

    # T1
    s.rect(1192, 140, 248, 110, "#FFFFFF", "#64B5F6", rx=10)
    s.image("03_retriever.png", 1208, 152, 64, 64)
    s.text(1288, 172, "T1 Retriever", size=13, bold=True, fill="#0D47A1")
    s.text(1288, 196, "top-m passages", size=12, fill="#455A64")
    s.text(1288, 220, "→ evidence brief", size=12, fill="#455A64")

    # T2
    s.rect(1192, 266, 248, 110, "#FFFFFF", "#64B5F6", rx=10)
    s.image("04_code_sandbox.png", 1208, 278, 64, 64)
    s.text(1288, 298, "T2 Code Sandbox", size=13, bold=True, fill="#0D47A1")
    s.text(1288, 322, "short Python", size=12, fill="#455A64")
    s.text(1288, 346, "→ stdout brief", size=12, fill="#455A64")

    # T3
    s.rect(1192, 392, 248, 110, "#FFFFFF", "#64B5F6", rx=10)
    s.image("05_calculator.png", 1208, 404, 64, 64)
    s.text(1288, 424, "T3 Calculator", size=13, bold=True, fill="#0D47A1")
    s.text(1288, 448, "exact arithmetic", size=12, fill="#455A64")
    s.text(1288, 472, "→ numeric brief", size=12, fill="#455A64")

    s.rect(1192, 520, 248, 28, "#FFF3E0", "#FFB74D", rx=6)
    s.text(1316, 539, "token: Text · Tool · Chip", size=11, bold=True, anchor="middle", fill="#E65100")

    # ════ Stage 1 SFT ════
    s.rect(16, 580, 720, 260, "#E3F2FD", "#64B5F6", rx=14, sw=1.6)
    s.text(36, 610, "Stage 1 · Protocol SFT (short)", size=14, bold=True, fill="#0D47A1")
    s.image("01_router_robot.png", 640, 596, 72, 72)
    s.text(36, 644, "Teach JSON schema: think_* · call_tool · self_consist · fuse · abstain",
           size=12, fill="#333333")
    s.text(36, 672, "Main demos:  low u → fast ;  mid u → slow ;  high / gap → tool",
           size=12, fill="#333333")
    s.text(36, 700, "Few conflict demos → abstain   ·   No cloning retrieval scores as labels",
           size=12, fill="#555555")
    s.rect(36, 724, 660, 90, "#FFFFFF", "#90CAF9", rx=10)
    s.text(52, 752, "Teacher–student protocol only (short)", size=13, bold=True, fill="#1565C0")
    s.text(52, 780, "Freeze backbone · train LoRA Router on schema + routing demos", size=12, fill="#455A64")
    s.text(52, 804, "🔥 LoRA on router head / adapters", size=12, fill="#E65100")

    # ════ Stage 2 GRPO ════
    s.rect(752, 580, 708, 260, "#EDE7F6", "#9575CD", rx=14, sw=1.6)
    s.text(772, 610, "Stage 2 · Route RL (GRPO) 🔥", size=14, bold=True, fill="#6A1B9A")
    s.image("07_reward.png", 1360, 596, 72, 72)
    s.math(772, 648, [
        ("R", False), (" = α", False), ("R", False), ("acc", True),
        (" + ρ", False), ("R", False), ("route", True),
        (" + γ", False), ("R", False), ("cal", True),
        (" − λ", False), ("R", False), ("cost", True),
    ], size=14, fill="#4A148C")
    s.text(772, 684, "α largest (acc) · ρ large (route) · γ mid (cal) · λ small (cost)",
           size=12, fill="#4527A0")
    s.text(772, 712, "Penalize path collapse · keep daily flow: estimate → route → execute → answer",
           size=12, fill="#555555")
    s.rect(772, 736, 660, 78, "#FFFFFF", "#B39DDB", rx=10)
    s.text(788, 764, "abstain stays rare · reward structured evidence when tool path used",
           size=12, fill="#4527A0")
    s.text(788, 792, "Curriculum prior over fast / slow / tool decisions", size=12, fill="#555555")

    return s


def main():
    sc = build()
    stem = "rot_framework"
    svg = to_svg(sc)
    svg_p, png_p = export_svg_png(svg, stem)
    pptx_p = export_pptx(sc, stem, png_p if png_p.exists() else None)
    print("SVG", svg_p, svg_p.stat().st_size)
    print("PNG", png_p, png_p.stat().st_size if png_p.exists() else 0)
    print("PPTX", pptx_p, pptx_p.stat().st_size)


if __name__ == "__main__":
    main()
