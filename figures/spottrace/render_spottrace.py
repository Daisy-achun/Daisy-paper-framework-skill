#!/usr/bin/env python3
"""SpotTrace Fig.1 — compositions/veritas-iclr × looks/sample-card-iclr

Invented CV method demo for paper-framework-diagram skill.
Same-source: layout Scene → SVG → PNG; layout → native PPTX.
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

ROOT = Path(__file__).resolve().parent
OUT = ROOT
CHIPS = ROOT / "chips"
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

    def line(self, x1, y1, x2, y2, sw=1.5, color="#333333", arrow=True):
        self.els.append(dict(kind="line", x1=x1, y1=y1, x2=x2, y2=y2,
                             sw=sw, color=color, arrow=arrow))


def to_svg(sc: Scene) -> str:
    parts = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        '''  <defs>
    <marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M0 0 L10 5 L0 10 z" fill="#333333"/>
    </marker>
    <filter id="sh"><feDropShadow dx="0" dy="1.2" stdDeviation="1.4" flood-opacity="0.11"/></filter>
    <style>.t{font-family:Helvetica,Arial,sans-serif;fill:#222}.tb{font-weight:700}.tm{font-style:italic}.mono{font-family:Menlo,Consolas,monospace}</style>
  </defs>''',
        f'  <rect width="{W}" height="{H}" fill="#FFFFFF"/>',
    ]
    for e in sc.els:
        k = e["kind"]
        if k == "rect":
            dash = ' stroke-dasharray="6 4"' if e["dash"] else ""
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
    # Prefer cairosvg / rsvg if available; else Chrome headless
    try:
        import cairosvg
        cairosvg.svg2png(bytestring=svg_text.encode(), write_to=str(png_p),
                         output_width=W * 2, output_height=H * 2)
        return svg_p, png_p
    except Exception:
        pass
    chrome = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    if Path(chrome).exists():
        html = OUT / f"_qa_{stem}.html"
        html.write_text(
            "<!DOCTYPE html><html><body style='margin:0;background:#fff'>"
            f"<img src='{svg_p.resolve().as_uri()}' width='{W*2}' height='{H*2}' "
            f"style='display:block'/></body></html>",
            encoding="utf-8",
        )
        subprocess.run(
            [chrome, "--headless", "--disable-gpu", f"--screenshot={png_p}",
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
            try:
                sh.adjustments[0] = 0.08
            except Exception:
                pass
            if e["dash"]:
                ln = sh._element.spPr.find(qn("a:ln"))
                if ln is None:
                    ln = etree.SubElement(sh._element.spPr, qn("a:ln"))
                etree.SubElement(ln, qn("a:prstDash")).set("val", "dash")
        elif k == "text":
            tw = max(80, int(len(e["content"]) * e["size"] * 0.55))
            xv = e["x"] - tw / 2 if e["anchor"] == "middle" else e["x"]
            yv = e["y"] - e["size"] - 2
            b = slide.shapes.add_textbox(X(xv), Y(yv), WW(tw), HH(e["size"] + 10))
            p = b.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if e["anchor"] == "middle" else PP_ALIGN.LEFT
            r = p.add_run(); r.text = e["content"]
            style(r, e["size"], e["bold"], e["italic"], e["fill"])
        elif k == "math":
            tw = 320
            xv = e["x"] - tw / 2 if e["anchor"] == "middle" else e["x"]
            yv = e["y"] - e["size"] - 2
            b = slide.shapes.add_textbox(X(xv), Y(yv), WW(tw), HH(e["size"] + 14))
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
        tb = proof.shapes.add_textbox(Inches(0.15), Inches(7.15), Inches(12), Inches(0.3))
        r = tb.text_frame.paragraphs[0].add_run()
        r.text = "PNG proof · SpotTrace · veritas-iclr × sample-card-iclr"
        r.font.size = Pt(10); r.font.name = "Helvetica"; r.font.color.rgb = rgb("#555555")

    pptx_p = OUT / f"{stem}_editable.pptx"
    prs.save(pptx_p)
    return pptx_p


def build() -> Scene:
    """Two-stage SpotTrace: Cold-Start Spot SFT + Trace-GRPO."""
    s = Scene()

    # Title + legend
    s.text(24, 28, "Fig. 1. SpotTrace: Spot-then-Trace grounded artifact reasoning for AIGI detection",
           size=16, bold=True)
    s.text(24, 48, "compositions/veritas-iclr  ×  looks/sample-card-iclr", size=11, fill="#666666")
    s.rect(1120, 14, 260, 36, "#FAFAFA", "#BDBDBD", rx=6, dash=True, sw=1.2)
    s.text(1140, 36, "🔥 trainable   ❄ frozen   ⚙ LoRA", size=11, fill="#444444")

    # ── Stage 1 shell ──
    s.rect(16, 58, 1368, 330, "#F5F5F5", "#CFCFCF", rx=12, sw=1.5)
    s.text(36, 84, "Stage 1 · Pattern-Guided Cold-Start (Spot SFT)", size=14, bold=True, fill="#424242")

    # Input image
    s.image("face_1.png", 40, 110, 72, 72, "#90A4AE")
    s.text(76, 202, "Image I", size=12, bold=True, anchor="middle")

    s.line(120, 146, 150, 146)

    # Frozen CLIP + LoRA (peach hero once)
    s.rect(150, 108, 150, 88, "#E8F5E9", "#66A86A", rx=8)
    s.text(225, 134, "CLIP-ViT ❄", size=13, bold=True, anchor="middle", fill="#2E7D32")
    s.text(225, 156, "global features", size=11, fill="#388E3C", anchor="middle")
    s.rect(168, 168, 114, 22, "#C8E6C9", "#66A86A", rx=10)
    s.text(225, 184, "⚙ LoRA 🔥", size=11, bold=True, anchor="middle", fill="#1B5E20")

    s.line(300, 146, 330, 146)

    # Region head (peach accent)
    s.rect(330, 108, 150, 88, "#FFE0B2", "#E65100", rx=8, sw=1.8)
    s.text(405, 134, "Region Head 🔥", size=13, bold=True, anchor="middle", fill="#BF360C")
    s.text(405, 156, "artifact boxes", size=11, fill="#E65100", anchor="middle")
    s.math(405, 180, [("b", False), ("i", True)], size=12, anchor="middle", fill="#BF360C")

    s.line(480, 146, 510, 146)

    # Sample cards band
    s.rect(510, 100, 520, 200, "#F3E5D8", "#C4A090", rx=10, dash=True, sw=1.4)
    s.text(520, 122, "SFT trajectories  ·  Spot → Think → Answer", size=12, bold=True, fill="#6D4C41")

    # good card
    s.rect(528, 136, 230, 150, "#E8F5E9", "#66A86A", rx=8)
    s.image("face_2.png", 540, 148, 48, 48, "#66A86A")
    s.text(600, 166, "✓ precise", size=12, bold=True, fill="#2E7D32")
    s.text(600, 186, "<spot> eyes </spot>", size=11, fill="#1B5E20")
    s.text(540, 214, "<think> blending halo</think>", size=11, fill="#333333")
    s.text(540, 236, "<answer> Fake </answer>", size=11, bold=True, fill="#C62828")
    s.math(540, 262, [("L", False), ("sft", True)], size=12, fill="#2E7D32")

    # bad card
    s.rect(780, 136, 230, 150, "#FFEBEE", "#E57373", rx=8)
    s.image("face_3.png", 792, 148, 48, 48, "#E57373")
    s.text(852, 166, "✗ vague", size=12, bold=True, fill="#C62828")
    s.text(852, 186, "<spot> ? </spot>", size=11, fill="#B71C1C")
    s.text(792, 214, "<think> looks odd</think>", size=11, fill="#333333")
    s.text(792, 236, "<answer> Fake </answer>", size=11, bold=True, fill="#C62828")
    s.text(792, 262, "dropped / down-weighted", size=11, fill="#8D6E63")

    s.line(1030, 200, 1060, 200)

    # Cold-started model
    s.rect(1060, 130, 280, 140, "#FFF3E0", "#E0A060", rx=10)
    s.text(1200, 168, "Cold-started Policy 🔥", size=13, bold=True, anchor="middle", fill="#E65100")
    s.text(1200, 194, "SpotTrace-SFT", size=12, anchor="middle", fill="#BF360C")
    s.text(1200, 220, "pattern injection done", size=11, anchor="middle", fill="#6D4C41")
    s.text(1200, 246, "→ hand off to Stage 2", size=11, bold=True, anchor="middle", fill="#5D4037")

    # ── Stage 2 shell ──
    s.rect(16, 402, 1368, 360, "#F5F5F5", "#CFCFCF", rx=12, sw=1.5)
    s.text(36, 428, "Stage 2 · Trace-GRPO (region-grounded group RL)", size=14, bold=True, fill="#424242")

    # Policy samples
    s.rect(36, 448, 120, 100, "#FFE0B2", "#E0A060", rx=8)
    s.text(96, 480, "Policy", size=13, bold=True, anchor="middle", fill="#E65100")
    s.text(96, 504, "SpotTrace-SFT", size=11, anchor="middle", fill="#6D4C41")
    s.text(96, 528, "🔥", size=14, anchor="middle")

    s.line(156, 498, 186, 498)

    # Group cards o1..oG
    s.rect(186, 448, 620, 200, "#E3F2FD", "#64B5F6", rx=10, dash=True, sw=1.4)
    s.text(196, 472, "Group rollouts", size=12, bold=True, fill="#1565C0")
    s.math(320, 472, [("o", False), ("1", True), (" … ", False), ("o", False), ("G", True)],
           size=12, fill="#0D47A1")

    # three sample chips
    for i, (nm, tag, ok) in enumerate([
        ("face_1.png", "bbox IoU↑", True),
        ("face_4.png", "missed ear", False),
        ("face_2.png", "format OK", True),
    ]):
        x = 210 + i * 190
        fill = "#E8F5E9" if ok else "#FFEBEE"
        stroke = "#66A86A" if ok else "#E57373"
        s.rect(x, 490, 170, 140, fill, stroke, rx=8)
        s.image(nm, x + 12, 502, 44, 44, stroke)
        s.math(x + 70, 520, [("o", False), (str(i + 1), True)], size=13, fill="#222")
        s.text(x + 70, 542, "✓" if ok else "✗", size=14, bold=True,
               fill="#2E7D32" if ok else "#C62828")
        s.text(x + 12, 566, "<think> local cue", size=11, fill="#333")
        s.text(x + 12, 586, tag, size=11, bold=True, fill="#333")
        s.text(x + 12, 608, "<answer>…", size=11, fill="#555")

    s.line(806, 548, 840, 548)

    # Reward sidebar (dashed green)
    s.rect(840, 448, 300, 280, "#E8F5E9", "#66A86A", rx=10, dash=True, sw=1.8)
    s.text(990, 476, "Trace reward", size=13, bold=True, anchor="middle", fill="#2E7D32")
    s.math(860, 510, [("R", False), (" = ", False), ("R", False), ("acc", True),
                      (" + ", False), ("R", False), ("iou", True),
                      (" + ", False), ("R", False), ("fmt", True)], size=13, fill="#1B5E20")
    s.text(860, 542, "• Acc: Real / Fake match", size=12, fill="#333")
    s.text(860, 568, "• IoU: predicted vs GT box", size=12, fill="#333")
    s.text(860, 594, "• Fmt: <spot><think><answer>", size=12, fill="#333")
    s.rect(860, 616, 260, 88, "#C8E6C9", "#66A86A", rx=8)
    s.text(990, 648, "Group advantage", size=12, bold=True, anchor="middle", fill="#1B5E20")
    s.math(990, 676, [("A", False), ("i", True), (" ← normalize ", False),
                      ("R", False), ("1…G", True)], size=12, anchor="middle", fill="#1B5E20")

    s.line(1140, 548, 1170, 548)

    # Final model + KL ref
    s.rect(1170, 448, 190, 160, "#C8E6C9", "#66A86A", rx=10, sw=1.8)
    s.text(1265, 490, "SpotTrace 🔥", size=14, bold=True, anchor="middle", fill="#1B5E20")
    s.text(1265, 518, "Trace-GRPO", size=12, anchor="middle", fill="#2E7D32")
    s.text(1265, 546, "policy updated", size=11, anchor="middle", fill="#33691E")
    s.text(1265, 574, "grounded detect", size=11, bold=True, anchor="middle", fill="#1B5E20")

    s.rect(1170, 628, 190, 72, "#EEEEEE", "#9E9E9E", rx=8, dash=True)
    s.text(1265, 656, "Reference ❄", size=12, bold=True, anchor="middle", fill="#616161")
    s.math(1265, 682, [("KL", False), ("(π‖π", False), ("ref", True), (")", False)],
           size=12, anchor="middle", fill="#616161")

    # dashed KL from policy area up - approximate line
    s.line(1265, 628, 1265, 608, color="#9E9E9E", arrow=False, sw=1.2)

    return s


def main():
    sc = build()
    stem = "spottrace_framework"
    svg = to_svg(sc)
    svg_p, png_p = export_svg_png(svg, stem)
    pptx_p = export_pptx(sc, stem, png_p if png_p.exists() else None)
    print("SVG", svg_p, svg_p.stat().st_size)
    print("PNG", png_p, png_p.stat().st_size if png_p.exists() else 0)
    print("PPTX", pptx_p, pptx_p.stat().st_size)
    # save mini method note
    (OUT / "METHOD.md").write_text(
        """# SpotTrace (invented demo Method)

**Spot-then-Trace grounded artifact reasoning for AI-generated image detection.**

## Pipeline
1. **Stage 1 Cold-Start (Spot SFT):** Frozen CLIP-ViT + LoRA; Region Head predicts artifact boxes; SFT on trajectories `<spot>…</spot><think>…</think><answer>…</answer>` with preference over vague spots.
2. **Stage 2 Trace-GRPO:** Group sample \(o_1…o_G\); reward \(R=R_{acc}+R_{iou}+R_{fmt}\); KL to frozen reference; obtain SpotTrace policy.

## Style
`compositions/veritas-iclr` × `looks/sample-card-iclr`
""",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
