#!/usr/bin/env python3
"""Band-Routing Tool-Aware Forensics Agent — Fig.1 (paper-framework-diagram).

Faithful to Method v2.0. Style from figures/refs_real (ATAR / Veritas / GRPO),
not GitHub demos. Typography floor ≥10pt. True math subscripts. Native PPTX.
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

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "figures"
CHIPS = OUT / "chips"
OUT.mkdir(parents=True, exist_ok=True)

W, H = 1400, 800


def data_uri(name: str) -> str:
    b64 = base64.b64encode((CHIPS / name).read_bytes()).decode("ascii")
    return f"data:image/png;base64,{b64}"


def chip(x, y, w, h, name, stroke="#7A8A6A"):
    return (
        f'<rect x="{x-1}" y="{y-1}" width="{w+2}" height="{h+2}" rx="3" '
        f'fill="#FFF" stroke="{stroke}" stroke-width="1.2"/>'
        f'<image href="{data_uri(name)}" x="{x}" y="{y}" width="{w}" height="{h}" '
        f'preserveAspectRatio="xMidYMid slice"/>'
    )


def r_sub(name: str, main_size: int = 12, sub_size: int | None = None) -> str:
    sub_size = sub_size or max(8, main_size - 3)
    return (
        f'R<tspan baseline-shift="sub" font-size="{sub_size}" font-style="italic">{name}</tspan>'
    )


def go_sub(band: str, main_size: int = 11, sub_size: int | None = None) -> str:
    """SVG: go_high → go<sub>high</sub> (true subscript, no underscore)."""
    sub_size = sub_size or max(8, main_size - 2)
    return (
        f'go<tspan baseline-shift="sub" font-size="{sub_size}">{band}</tspan>'
    )


def math_term(greek: str, sub: str, main_size: int = 11) -> str:
    return f"{greek}{r_sub(sub, main_size)}"


SVG = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <defs>
    <marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M0 0 L10 5 L0 10 z" fill="#4A6FA5"/>
    </marker>
    <filter id="sh"><feDropShadow dx="0" dy="1" stdDeviation="1.2" flood-opacity="0.08"/></filter>
    <style>
      .t{{font-family:Helvetica,Arial,sans-serif;fill:#222}}
      .tb{{font-weight:700}}
      .tm{{font-style:italic}}
    </style>
  </defs>
  <rect width="{W}" height="{H}" fill="#FFFFFF"/>

  <text x="24" y="28" class="t tb" font-size="18">Fig. 1. Band-Routing Tool-Aware Forensics Agent (v2.0)</text>
  <g transform="translate(1020,10)">
    <text x="0" y="14" font-size="14">🔥</text><text x="20" y="14" class="t" font-size="12">Trainable / LoRA</text>
    <text x="160" y="14" font-size="14">❄</text><text x="180" y="14" class="t" font-size="12">Frozen tools</text>
  </g>

  <rect x="16" y="42" width="1368" height="408" rx="12" fill="#FFF8EC" stroke="#E0D2B8" filter="url(#sh)"/>
  <text x="32" y="68" class="t tb" font-size="15">(a) Inference — Band-Routing Tool-Aware Agent</text>

  <g filter="url(#sh)">
    {chip(36, 86, 118, 90, "input.png", "#7A8A6A")}
    <text x="95" y="196" class="t tb" font-size="11" text-anchor="middle">Input image x</text>
  </g>
  <rect x="36" y="208" width="118" height="34" rx="5" fill="#D6E6F5" stroke="#5B7A9D"/>
  <text x="95" y="230" class="t tb tm" font-size="12" text-anchor="middle">G(x) / D(x)</text>
  <text x="95" y="254" class="t" font-size="10" text-anchor="middle" fill="#555">priors → Top-K</text>

  <rect x="36" y="268" width="118" height="160" rx="6" fill="#D6E6F5" stroke="#5B7A9D"/>
  <text x="95" y="290" class="t tb" font-size="12" text-anchor="middle">Band candidates</text>
  {chip(44, 302, 46, 46, "high_attn.png", "#5B7A9D")}
  {chip(100, 302, 46, 46, "low_ela.png", "#5A9A5A")}
  <text x="67" y="366" class="t tb" font-size="10" text-anchor="middle">High</text>
  <text x="123" y="366" class="t tb" font-size="10" text-anchor="middle">Low</text>
  <text x="95" y="398" class="t" font-size="10" text-anchor="middle" fill="#555">not forced</text>
  <text x="95" y="416" class="t" font-size="10" text-anchor="middle" fill="#555">candidates only</text>

  <line x1="154" y1="130" x2="186" y2="150" stroke="#4A6FA5" stroke-width="1.4" marker-end="url(#a)"/>

  <rect x="186" y="86" width="228" height="342" rx="8" fill="#F7D6C8" stroke="#C48B6A" stroke-width="2" filter="url(#sh)"/>
  <text x="300" y="114" class="t tb" font-size="14" text-anchor="middle">Policy Agent 🔥</text>
  <text x="300" y="136" class="t" font-size="12" text-anchor="middle" fill="#444">Qwen2.5-VL + LoRA</text>

  <circle cx="300" cy="208" r="56" fill="none" stroke="#C48B6A" stroke-width="1.6" stroke-dasharray="5 3"/>
  <rect x="255" y="168" width="90" height="26" rx="5" fill="#FAD7C5" stroke="#C48B6A"/>
  <text x="300" y="186" class="t tb" font-size="11" text-anchor="middle">Route {go_sub('*', 11)}</text>
  <rect x="255" y="202" width="90" height="26" rx="5" fill="#D8F0D8" stroke="#5A9A5A"/>
  <text x="300" y="220" class="t tb" font-size="11" text-anchor="middle">Call tool</text>
  <rect x="255" y="236" width="90" height="26" rx="5" fill="#D6E6F5" stroke="#5B7A9D"/>
  <text x="300" y="254" class="t tb" font-size="11" text-anchor="middle">Observe</text>

  <rect x="204" y="292" width="192" height="118" rx="6" fill="#FAD7C5" stroke="#C48B6A" stroke-width="1.4"/>
  <text x="300" y="316" class="t tb" font-size="12" text-anchor="middle">Step A · band route</text>
  <rect x="214" y="330" width="54" height="26" rx="4" fill="#FFF" stroke="#5A9A5A"/>
  <text x="241" y="348" class="t tb" font-size="10" text-anchor="middle">{go_sub('high', 10)}</text>
  <rect x="274" y="330" width="52" height="26" rx="4" fill="#FFF" stroke="#5B7A9D"/>
  <text x="300" y="348" class="t tb" font-size="10" text-anchor="middle">{go_sub('low', 10)}</text>
  <rect x="332" y="330" width="54" height="26" rx="4" fill="#FFF" stroke="#C47A8A"/>
  <text x="359" y="348" class="t tb" font-size="10" text-anchor="middle">{go_sub('both', 10)}</text>
  <text x="300" y="392" class="t tm" font-size="11" text-anchor="middle" fill="#6A5A40">where is evidence?</text>

  <line x1="414" y1="200" x2="444" y2="160" stroke="#4A6FA5" stroke-width="1.4" marker-end="url(#a)"/>
  <line x1="414" y1="240" x2="444" y2="260" stroke="#4A6FA5" stroke-width="1.3" marker-end="url(#a)"/>

  <rect x="444" y="86" width="536" height="342" rx="8" fill="#FFFFFF" stroke="#D0C4B0" filter="url(#sh)"/>
  <text x="460" y="112" class="t tb" font-size="13">Example trajectories</text>

  <rect x="460" y="126" width="244" height="172" rx="6" fill="#EAF2FB" stroke="#B0C4D8"/>
  <text x="474" y="148" class="t tb" font-size="12" fill="#2A7A3A">GenImage · {go_sub('high', 12)}</text>
  <text x="474" y="170" class="t" font-size="11" fill="#333">1 Route: high-semantic</text>
  <text x="474" y="190" class="t" font-size="11" fill="#333">2 Call: T2 / VLM</text>
  <text x="474" y="210" class="t" font-size="11" fill="#333">3 Observe: score_high</text>
  <text x="474" y="232" class="t tb" font-size="11" fill="#5B7A9D">→ adopt (skip {go_sub('low', 11)})</text>
  {chip(554, 246, 56, 40, "high_attn.png", "#5B7A9D")}

  <rect x="716" y="126" width="244" height="172" rx="6" fill="#F7D6C8" stroke="#C48B6A"/>
  <text x="730" y="148" class="t tb" font-size="12" fill="#B05050">Chameleon · {go_sub('low', 12)}</text>
  <text x="730" y="170" class="t" font-size="11" fill="#333">1 Route: low / expert</text>
  <text x="730" y="190" class="t" font-size="11" fill="#333">2 Call: T1 · T3 ELA</text>
  <text x="730" y="210" class="t" font-size="11" fill="#333">3 Observe: score_low</text>
  <text x="730" y="232" class="t tb" font-size="11" fill="#C48B6A">→ beat expert_low</text>
  {chip(810, 246, 56, 40, "low_ela.png", "#5A9A5A")}

  <rect x="460" y="310" width="500" height="100" rx="6" fill="#F5F5F5" stroke="#B0B0B0" stroke-dasharray="4 2"/>
  <text x="474" y="336" class="t tb" font-size="12" fill="#5B7A9D">Answer · path log</text>
  <text x="474" y="360" class="t" font-size="11" fill="#222">{{"route":"{go_sub('low', 11)}", "tools":["T1","T3"], "fake_score":0.81}}</text>
  <text x="474" y="386" class="t tm" font-size="11" fill="#555">reject = brake only · not the main skill</text>

  <rect x="1000" y="86" width="366" height="342" rx="8" fill="#EAF2FB" stroke="#5B7A9D" filter="url(#sh)"/>
  <text x="1183" y="114" class="t tb" font-size="14" text-anchor="middle">Tool Bank ❄</text>
  <text x="1183" y="134" class="t" font-size="11" text-anchor="middle" fill="#555">frozen · external experts</text>

  <rect x="1016" y="150" width="160" height="62" rx="6" fill="#FFF" stroke="#5A9A5A"/>
  <text x="1096" y="176" class="t tb" font-size="12" text-anchor="middle">T1 logistic</text>
  <text x="1096" y="196" class="t" font-size="10" text-anchor="middle" fill="#555">score_low</text>
  <rect x="1188" y="150" width="160" height="62" rx="6" fill="#FFF" stroke="#5A9A5A"/>
  <text x="1268" y="176" class="t tb" font-size="12" text-anchor="middle">T2 high clues</text>
  <text x="1268" y="196" class="t" font-size="10" text-anchor="middle" fill="#555">region brief</text>

  <rect x="1016" y="224" width="160" height="62" rx="6" fill="#FFF" stroke="#5A9A5A"/>
  <text x="1096" y="250" class="t tb" font-size="12" text-anchor="middle">T3 ELA / HP</text>
  <text x="1096" y="270" class="t" font-size="10" text-anchor="middle" fill="#555">artifact map</text>
  <rect x="1188" y="224" width="160" height="62" rx="6" fill="#FFF" stroke="#5A9A5A"/>
  <text x="1268" y="250" class="t tb" font-size="12" text-anchor="middle">T4 re-query</text>
  <text x="1268" y="270" class="t" font-size="10" text-anchor="middle" fill="#555">refresh bands</text>

  <rect x="1016" y="300" width="70" height="52" rx="5" fill="#FFF" stroke="#5A9A5A"/>
  {chip(1022, 304, 58, 44, "highpass.png", "#5A9A5A")}
  <text x="1051" y="368" class="t" font-size="10" text-anchor="middle" fill="#555">T3 chip</text>

  <rect x="1096" y="300" width="252" height="106" rx="6" fill="#F5C6C8" stroke="#C47A8A"/>
  <text x="1222" y="336" class="t tb" font-size="12" text-anchor="middle">Step B</text>
  <text x="1222" y="360" class="t tb" font-size="11" text-anchor="middle">call / fuse / reject</text>
  <text x="1222" y="384" class="t" font-size="10" text-anchor="middle" fill="#555">pick useful expert</text>

  <rect x="16" y="466" width="680" height="286" rx="12" fill="#EAF2FB" stroke="#B0C4D8" filter="url(#sh)"/>
  <text x="32" y="496" class="t tb" font-size="15">(b1) Stage 1 · SFT (protocol)</text>

  <rect x="40" y="516" width="200" height="112" rx="6" fill="#FFF" stroke="#B0B0B0"/>
  <text x="52" y="544" class="t tb" font-size="12">High-prefer</text>
  <text x="52" y="568" class="t" font-size="11" fill="#333">→ {go_sub('high', 11)} → T2</text>
  <text x="52" y="596" class="t tb" font-size="11" fill="#2A7A3A">schema OK</text>

  <rect x="256" y="516" width="200" height="112" rx="6" fill="#FFF" stroke="#B0B0B0"/>
  <text x="268" y="544" class="t tb" font-size="12">Low-prefer</text>
  <text x="268" y="568" class="t" font-size="11" fill="#333">→ {go_sub('low', 11)} → T1/T3</text>
  <text x="268" y="596" class="t tb" font-size="11" fill="#B05050">schema OK</text>

  <rect x="472" y="516" width="204" height="112" rx="6" fill="#FFF" stroke="#C47A8A"/>
  <text x="484" y="544" class="t tb" font-size="12">Conflict (few)</text>
  <text x="484" y="568" class="t" font-size="11" fill="#333">reject → re-route</text>
  <text x="484" y="596" class="t tb" font-size="11" fill="#C47A8A">✗ no score clone</text>

  <rect x="40" y="646" width="636" height="84" rx="6" fill="#D6E6F5" stroke="#5B7A9D"/>
  <text x="56" y="678" class="t tb" font-size="12">Route → Call → Observe → Answer</text>
  <text x="56" y="706" class="t" font-size="11" fill="#333">JSON schema · short LoRA SFT · 🔥 SFT Training</text>

  <rect x="712" y="466" width="672" height="286" rx="12" fill="#F0EAF8" stroke="#D0C4E0" filter="url(#sh)"/>
  <text x="728" y="496" class="t tb" font-size="15">(b2) Stage 2 · GRPO</text>

  <rect x="728" y="516" width="128" height="78" rx="6" fill="#E7F2E9" stroke="#5A9A5A"/>
  <text x="792" y="546" class="t tb" font-size="12" text-anchor="middle">O₁ ✓</text>
  <text x="792" y="570" class="t" font-size="11" text-anchor="middle" fill="#2A7A3A">{go_sub('low', 11)}+T1</text>
  <rect x="868" y="516" width="128" height="78" rx="6" fill="#FDECEC" stroke="#C47A8A"/>
  <text x="932" y="546" class="t tb" font-size="12" text-anchor="middle">O₂ ✗</text>
  <text x="932" y="570" class="t" font-size="11" text-anchor="middle" fill="#B05050">wrong band</text>
  <rect x="1008" y="516" width="128" height="78" rx="6" fill="#FDECEC" stroke="#C47A8A"/>
  <text x="1072" y="546" class="t tb" font-size="12" text-anchor="middle">O<tspan baseline-shift="sub" font-size="9">G</tspan> ✗</text>
  <text x="1072" y="570" class="t" font-size="11" text-anchor="middle" fill="#B05050">blind follow</text>

  <rect x="1150" y="512" width="214" height="86" rx="6" fill="#F7D6C8" stroke="#C48B6A"/>
  <text x="1257" y="536" class="t tb tm" font-size="11" text-anchor="middle">R = {math_term('α', 'task')} + {math_term('ρ', 'route')}</text>
  <text x="1257" y="558" class="t tb tm" font-size="11" text-anchor="middle">+ {math_term('γ', 'select')} + {math_term('β', 'reject')} − {math_term('λ', 'cost')}</text>
  <text x="1257" y="580" class="t" font-size="10" text-anchor="middle" fill="#555">α ≫ ρ, γ &gt; β, λ</text>

  <rect x="728" y="612" width="150" height="58" rx="5" fill="#FFF" stroke="#5A9A5A"/>
  <text x="803" y="636" class="t tb tm" font-size="13" text-anchor="middle">{r_sub('task', 13)}</text>
  <text x="803" y="656" class="t" font-size="10" text-anchor="middle" fill="#555">final label</text>
  <rect x="892" y="612" width="150" height="58" rx="5" fill="#FFF" stroke="#5B7A9D"/>
  <text x="967" y="636" class="t tb tm" font-size="13" text-anchor="middle">{r_sub('route', 13)}</text>
  <text x="967" y="656" class="t" font-size="10" text-anchor="middle" fill="#555">correct band</text>
  <rect x="1056" y="612" width="150" height="58" rx="5" fill="#FFF" stroke="#5B7A9D"/>
  <text x="1131" y="636" class="t tb tm" font-size="13" text-anchor="middle">{r_sub('select', 13)}</text>
  <text x="1131" y="656" class="t" font-size="10" text-anchor="middle" fill="#555">useful tools</text>
  <rect x="1220" y="612" width="144" height="58" rx="5" fill="#FFF" stroke="#C48B6A"/>
  <text x="1292" y="636" class="t tb tm" font-size="12" text-anchor="middle">{r_sub('reject', 12)}/{r_sub('cost', 12)}</text>
  <text x="1292" y="656" class="t" font-size="10" text-anchor="middle" fill="#555">brake · small</text>

  <rect x="728" y="684" width="636" height="48" rx="5" fill="#FAD7C5" stroke="#C48B6A"/>
  <text x="1046" y="714" class="t tb" font-size="12" text-anchor="middle">🔥 GRPO — route → select → adopt/fuse · reject rare</text>

  <g transform="translate(24,770)">
    <rect width="12" height="12" rx="2" fill="#D6E6F5" stroke="#5B7A9D"/><text x="18" y="11" class="t" font-size="11">Vision / tools</text>
    <rect x="140" width="12" height="12" rx="2" fill="#FAD7C5" stroke="#C48B6A"/><text x="158" y="11" class="t" font-size="11">Policy / GRPO</text>
    <rect x="300" width="12" height="12" rx="2" fill="#EAF2FB" stroke="#B0C4D8"/><text x="318" y="11" class="t" font-size="11">SFT</text>
    <rect x="380" width="12" height="12" rx="2" fill="#F0EAF8" stroke="#D0C4E0"/><text x="398" y="11" class="t" font-size="11">RL</text>
  </g>
</svg>
'''


def write_svg_png():
    assert "<!--" not in SVG
    svg_path = OUT / "tool_aware_vlm_grpo_framework.svg"
    svg_path.write_text(SVG, encoding="utf-8")
    png_path = OUT / "tool_aware_vlm_grpo_framework.png"
    # HTML wrapper forces 2× raster (direct SVG screenshot often stays 1×).
    html_path = OUT / "_render_tmp.html"
    html_path.write_text(
        "<!DOCTYPE html><html><head><meta charset='utf-8'>"
        "<style>html,body{margin:0;background:#fff}img{display:block;width:2800px;height:1600px}</style>"
        f"</head><body><img src='{svg_path.as_uri()}' width='2800' height='1600'/></body></html>",
        encoding="utf-8",
    )
    chrome = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    subprocess.run(
        [
            chrome,
            "--headless",
            "--disable-gpu",
            f"--screenshot={png_path}",
            "--window-size=2800,1600",
            html_path.as_uri(),
        ],
        check=False,
        capture_output=True,
    )
    html_path.unlink(missing_ok=True)
    return svg_path, png_path


def write_native_pptx():
    SX, SY = 13.333 / W, 7.5 / H

    def X(v):
        return int(v * SX * 914400)

    def Y(v):
        return int(v * SY * 914400)

    def WW(v):
        return int(v * SX * 914400)

    def HH(v):
        return int(v * SY * 914400)

    def R(c):
        c = c.lstrip("#")
        if len(c) == 3:
            c = "".join(ch * 2 for ch in c)
        return RGBColor(int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16))

    def box(slide, xv, yv, wv, hv, fill, stroke, sw=1.2, dash=False):
        sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, X(xv), Y(yv), WW(wv), HH(hv))
        sh.fill.solid()
        sh.fill.fore_color.rgb = R(fill)
        sh.line.color.rgb = R(stroke)
        sh.line.width = Pt(sw)
        try:
            sh.adjustments[0] = 0.07
        except Exception:
            pass
        if dash:
            ln = sh._element.spPr.find(qn("a:ln"))
            if ln is None:
                ln = etree.SubElement(sh._element.spPr, qn("a:ln"))
            d = etree.SubElement(ln, qn("a:prstDash"))
            d.set("val", "dash")
        return sh

    def _style_run(run, size, bold=False, italic=False, col="#222222", sub=False):
        run.font.name = "Helvetica"
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.italic = italic
        run.font.color.rgb = R(col)
        if sub:
            rPr = run._r.get_or_add_rPr()
            rPr.set("baseline", "-25000")

    def txt(slide, xv, yv, wv, hv, lines, align=PP_ALIGN.CENTER):
        b = slide.shapes.add_textbox(X(xv), Y(yv), WW(wv), HH(hv))
        tf = b.text_frame
        tf.word_wrap = True
        first = True
        for item in lines:
            if isinstance(item, str):
                item = (item, 12, False, False, "#222222")
            text, size, bold, italic, col = item
            assert size >= 10, f"font too small: {size} — {text}"
            p = tf.paragraphs[0] if first else tf.add_paragraph()
            first = False
            p.alignment = align
            p.space_before = Pt(0)
            p.space_after = Pt(0)
            r = p.add_run()
            r.text = text
            _style_run(r, size, bold, italic, col)
        return b

    def txt_math(
        slide,
        xv,
        yv,
        wv,
        hv,
        segments,
        align=PP_ALIGN.CENTER,
        size=11,
        bold=True,
        italic=True,
        col="#5B7A9D",
    ):
        b = slide.shapes.add_textbox(X(xv), Y(yv), WW(wv), HH(hv))
        tf = b.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.alignment = align
        p.space_before = Pt(0)
        p.space_after = Pt(0)
        for seg_text, is_sub in segments:
            r = p.add_run()
            r.text = seg_text
            _style_run(r, max(8, size - 3) if is_sub else size, bold, italic, col, sub=is_sub)
        return b

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    slide = prs.slides.add_slide(prs.slide_layouts[6])

    txt(
        slide,
        24,
        6,
        1000,
        28,
        [("Fig. 1. Band-Routing Tool-Aware Forensics Agent (v2.0)", 17, True, False, "#222")],
        PP_ALIGN.LEFT,
    )
    txt(slide, 1020, 8, 300, 22, [("🔥 Trainable/LoRA   ❄ Frozen", 11, False, False, "#555")], PP_ALIGN.LEFT)

    box(slide, 16, 42, 1368, 408, "#FFF8EC", "#E0D2B8", 1.2)
    txt(
        slide,
        32,
        48,
        900,
        24,
        [("(a) Inference — Band-Routing Tool-Aware Agent", 14, True, False, "#222")],
        PP_ALIGN.LEFT,
    )

    slide.shapes.add_picture(str(CHIPS / "input.png"), X(36), Y(86), WW(118), HH(90))
    txt(slide, 36, 182, 118, 18, [("Input image x", 11, True, False, "#222")])
    box(slide, 36, 208, 118, 34, "#D6E6F5", "#5B7A9D")
    txt(slide, 36, 208, 118, 34, [("G(x) / D(x)", 12, True, True, "#222")])
    box(slide, 36, 268, 118, 160, "#D6E6F5", "#5B7A9D")
    txt(slide, 36, 272, 118, 22, [("Band candidates", 12, True, False, "#222")])
    slide.shapes.add_picture(str(CHIPS / "high_attn.png"), X(44), Y(302), WW(46), HH(46))
    slide.shapes.add_picture(str(CHIPS / "low_ela.png"), X(100), Y(302), WW(46), HH(46))
    txt(slide, 44, 354, 46, 16, [("High", 10, True, False, "#555")])
    txt(slide, 100, 354, 46, 16, [("Low", 10, True, False, "#555")])
    txt(slide, 36, 388, 118, 32, [("not forced", 10, False, False, "#555"), ("candidates only", 10, False, False, "#555")])

    box(slide, 186, 86, 228, 342, "#F7D6C8", "#C48B6A", 2.0)
    txt(
        slide,
        186,
        94,
        228,
        44,
        [("Policy Agent 🔥", 14, True, False, "#222"), ("Qwen2.5-VL + LoRA", 12, False, False, "#444")],
    )
    box(slide, 255, 168, 90, 26, "#FAD7C5", "#C48B6A")
    txt_math(
        slide, 255, 168, 90, 26,
        [("Route go", False), ("*", True)],
        size=11, bold=True, italic=False, col="#222",
    )
    box(slide, 255, 202, 90, 26, "#D8F0D8", "#5A9A5A")
    txt(slide, 255, 202, 90, 26, [("Call tool", 11, True, False, "#222")])
    box(slide, 255, 236, 90, 26, "#D6E6F5", "#5B7A9D")
    txt(slide, 255, 236, 90, 26, [("Observe", 11, True, False, "#222")])
    box(slide, 204, 292, 192, 118, "#FAD7C5", "#C48B6A", 1.4)
    txt(slide, 204, 300, 192, 28, [("Step A · band route", 12, True, False, "#222")])
    txt_math(
        slide, 204, 332, 192, 28,
        [
            ("go", False), ("high", True), (" | ", False),
            ("go", False), ("low", True), (" | ", False),
            ("go", False), ("both", True),
        ],
        size=11, bold=True, italic=False, col="#222",
    )
    txt(slide, 204, 364, 192, 28, [("where is evidence?", 11, False, True, "#6A5A40")])

    box(slide, 444, 86, 536, 342, "#FFFFFF", "#D0C4B0")
    txt(slide, 460, 94, 500, 22, [("Example trajectories", 13, True, False, "#222")], PP_ALIGN.LEFT)
    box(slide, 460, 126, 244, 172, "#EAF2FB", "#B0C4D8")
    txt_math(
        slide, 472, 132, 220, 24,
        [("GenImage · go", False), ("high", True)],
        align=PP_ALIGN.LEFT, size=12, bold=True, italic=False, col="#2A7A3A",
    )
    txt(
        slide, 472, 156, 220, 72,
        [
            ("1 Route: high-semantic", 11, False, False, "#333"),
            ("2 Call: T2 / VLM", 11, False, False, "#333"),
            ("3 Observe: score_high", 11, False, False, "#333"),
        ],
        PP_ALIGN.LEFT,
    )
    txt_math(
        slide, 472, 224, 220, 22,
        [("→ adopt (skip go", False), ("low", True), (")", False)],
        align=PP_ALIGN.LEFT, size=11, bold=True, italic=False, col="#5B7A9D",
    )
    slide.shapes.add_picture(str(CHIPS / "high_attn.png"), X(554), Y(246), WW(56), HH(40))
    box(slide, 716, 126, 244, 172, "#F7D6C8", "#C48B6A")
    txt_math(
        slide, 728, 132, 220, 24,
        [("Chameleon · go", False), ("low", True)],
        align=PP_ALIGN.LEFT, size=12, bold=True, italic=False, col="#B05050",
    )
    txt(
        slide, 728, 156, 220, 72,
        [
            ("1 Route: low / expert", 11, False, False, "#333"),
            ("2 Call: T1 · T3 ELA", 11, False, False, "#333"),
            ("3 Observe: score_low", 11, False, False, "#333"),
        ],
        PP_ALIGN.LEFT,
    )
    txt(slide, 728, 224, 220, 22, [("→ beat expert_low", 11, True, False, "#C48B6A")], PP_ALIGN.LEFT)
    slide.shapes.add_picture(str(CHIPS / "low_ela.png"), X(810), Y(246), WW(56), HH(40))
    box(slide, 460, 310, 500, 100, "#F5F5F5", "#B0B0B0", dash=True)
    txt(slide, 474, 318, 472, 22, [("Answer · path log", 12, True, False, "#5B7A9D")], PP_ALIGN.LEFT)
    txt_math(
        slide, 474, 340, 472, 24,
        [
            ('{"route":"', False), ("go", False), ("low", True),
            ('","tools":["T1","T3"],"fake_score":0.81}', False),
        ],
        align=PP_ALIGN.LEFT, size=11, bold=False, italic=False, col="#222",
    )
    txt(
        slide, 474, 368, 472, 28,
        [("reject = brake only · not the main skill", 11, False, True, "#555")],
        PP_ALIGN.LEFT,
    )

    box(slide, 1000, 86, 366, 342, "#EAF2FB", "#5B7A9D")
    txt(
        slide,
        1000,
        94,
        366,
        40,
        [("Tool Bank ❄", 14, True, False, "#222"), ("frozen · external experts", 11, False, False, "#555")],
    )
    for i, (t, d) in enumerate(
        [
            ("T1 logistic", "score_low"),
            ("T2 high clues", "region brief"),
            ("T3 ELA / HP", "artifact map"),
            ("T4 re-query", "refresh bands"),
        ]
    ):
        xx = 1016 + (i % 2) * 172
        yy = 150 + (i // 2) * 74
        box(slide, xx, yy, 160, 62, "#FFFFFF", "#5A9A5A")
        txt(slide, xx, yy, 160, 62, [(t, 12, True, False, "#222"), (d, 10, False, False, "#555")])
    box(slide, 1016, 300, 70, 52, "#FFFFFF", "#5A9A5A")
    slide.shapes.add_picture(str(CHIPS / "highpass.png"), X(1022), Y(304), WW(58), HH(44))
    txt(slide, 1016, 356, 70, 16, [("T3 chip", 10, False, False, "#555")])
    box(slide, 1096, 300, 252, 106, "#F5C6C8", "#C47A8A")
    txt(
        slide,
        1096,
        318,
        252,
        80,
        [
            ("Step B", 12, True, False, "#222"),
            ("call / fuse / reject", 11, True, False, "#222"),
            ("pick useful expert", 10, False, False, "#555"),
        ],
    )

    box(slide, 16, 466, 680, 286, "#EAF2FB", "#B0C4D8", 1.2)
    txt(slide, 32, 474, 640, 24, [("(b1) Stage 1 · SFT (protocol)", 14, True, False, "#222")], PP_ALIGN.LEFT)
    box(slide, 40, 516, 200, 112, "#FFFFFF", "#B0B0B0")
    txt(slide, 52, 528, 176, 24, [("High-prefer", 12, True, False, "#222")], PP_ALIGN.LEFT)
    txt_math(
        slide, 52, 552, 176, 24,
        [("→ go", False), ("high", True), (" → T2", False)],
        align=PP_ALIGN.LEFT, size=11, bold=False, italic=False, col="#333",
    )
    txt(slide, 52, 580, 176, 24, [("schema OK", 11, True, False, "#2A7A3A")], PP_ALIGN.LEFT)
    box(slide, 256, 516, 200, 112, "#FFFFFF", "#B0B0B0")
    txt(slide, 268, 528, 176, 24, [("Low-prefer", 12, True, False, "#222")], PP_ALIGN.LEFT)
    txt_math(
        slide, 268, 552, 176, 24,
        [("→ go", False), ("low", True), (" → T1/T3", False)],
        align=PP_ALIGN.LEFT, size=11, bold=False, italic=False, col="#333",
    )
    txt(slide, 268, 580, 176, 24, [("schema OK", 11, True, False, "#B05050")], PP_ALIGN.LEFT)
    box(slide, 472, 516, 204, 112, "#FFFFFF", "#C47A8A")
    txt(
        slide,
        484,
        528,
        180,
        90,
        [("Conflict (few)", 12, True, False, "#222"), ("reject → re-route", 11, False, False, "#333"), ("✗ no score clone", 11, True, False, "#C47A8A")],
        PP_ALIGN.LEFT,
    )
    box(slide, 40, 646, 636, 84, "#D6E6F5", "#5B7A9D")
    txt(
        slide,
        56,
        658,
        600,
        60,
        [("Route → Call → Observe → Answer", 12, True, False, "#222"), ("JSON schema · short LoRA SFT · 🔥 SFT", 11, False, False, "#333")],
        PP_ALIGN.LEFT,
    )

    box(slide, 712, 466, 672, 286, "#F0EAF8", "#D0C4E0", 1.2)
    txt(slide, 728, 474, 640, 24, [("(b2) Stage 2 · GRPO", 14, True, False, "#222")], PP_ALIGN.LEFT)
    box(slide, 728, 516, 128, 78, "#E7F2E9", "#5A9A5A")
    txt(slide, 728, 520, 128, 28, [("O₁ ✓", 12, True, False, "#222")])
    txt_math(
        slide, 728, 548, 128, 28,
        [("go", False), ("low", True), ("+T1", False)],
        size=11, bold=False, italic=False, col="#2A7A3A",
    )
    box(slide, 868, 516, 128, 78, "#FDECEC", "#C47A8A")
    txt(slide, 868, 516, 128, 78, [("O₂ ✗", 12, True, False, "#222"), ("wrong band", 11, False, False, "#B05050")])
    box(slide, 1008, 516, 128, 78, "#FDECEC", "#C47A8A")
    txt_math(slide, 1008, 524, 128, 28, [("O", False), ("G", True), (" ✗", False)], size=12, bold=True, italic=False, col="#222")
    txt(slide, 1008, 552, 128, 30, [("blind follow", 11, False, False, "#B05050")])
    box(slide, 1150, 512, 214, 86, "#F7D6C8", "#C48B6A")
    txt_math(
        slide,
        1154,
        518,
        206,
        28,
        [("R = α", False), ("R", False), ("task", True), (" + ρ", False), ("R", False), ("route", True)],
        size=11,
        bold=True,
        italic=True,
        col="#5B7A9D",
    )
    txt_math(
        slide,
        1154,
        544,
        206,
        28,
        [("+ γ", False), ("R", False), ("select", True), (" + β", False), ("R", False), ("reject", True), (" − λ", False), ("R", False), ("cost", True)],
        size=11,
        bold=True,
        italic=True,
        col="#5B7A9D",
    )
    txt(slide, 1154, 572, 206, 20, [("α ≫ ρ, γ > β, λ", 10, False, False, "#555")])
    reward_cards = [
        ([("R", False), ("task", True)], "final label", "#5A9A5A"),
        ([("R", False), ("route", True)], "correct band", "#5B7A9D"),
        ([("R", False), ("select", True)], "useful tools", "#5B7A9D"),
        ([("R", False), ("reject", True), ("/", False), ("R", False), ("cost", True)], "brake · small", "#C48B6A"),
    ]
    for i, (segs, desc, st) in enumerate(reward_cards):
        box(slide, 728 + i * 164, 612, 150, 58, "#FFFFFF", st)
        txt_math(slide, 728 + i * 164, 616, 150, 26, segs, size=13, bold=True, italic=True, col="#222")
        txt(slide, 728 + i * 164, 642, 150, 22, [(desc, 10, False, False, "#555")])
    box(slide, 728, 684, 636, 48, "#FAD7C5", "#C48B6A")
    txt(slide, 728, 684, 636, 48, [("🔥 GRPO — route → select → adopt/fuse · reject rare", 12, True, False, "#222")])

    out = OUT / "tool_aware_vlm_grpo_framework_editable.pptx"
    prs.save(out)
    prs.save(OUT / "tool_aware_vlm_grpo_framework.pptx")
    return out


def main():
    svg, png = write_svg_png()
    pptx = write_native_pptx()
    print(f"SVG:  {svg}")
    print(f"PNG:  {png} ({png.stat().st_size if png.exists() else 0})")
    print(f"PPTX: {pptx}")


if __name__ == "__main__":
    main()
