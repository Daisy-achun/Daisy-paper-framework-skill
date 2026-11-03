#!/usr/bin/env python3
"""ATAR (Tan et al., MM'26) Fig.1 — Dual-Stream Forensic Reasoning + Forensics Curriculum.

Style: compositions/agent-loop × looks/agent-panel (cream gold grammar).
Faithful to Method §§3.1–3.4. Same-source SVG → PNG → native PPTX.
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
STEM = "atar_framework"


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


def c_sub(name: str, main_size: int = 11) -> str:
    return (
        f'c<tspan baseline-shift="sub" font-size="{max(8, main_size-3)}" '
        f'font-style="italic">{name}</tspan>'
    )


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

  <text x="24" y="28" class="t tb" font-size="16">Fig. 1. ATAR — Agentic Tool-Augmented Reasoning for Explainable Image Forgery Detection</text>
  <g transform="translate(1020,10)">
    <text x="0" y="14" font-size="14">🔥</text><text x="20" y="14" class="t" font-size="12">Trainable / LoRA</text>
    <text x="160" y="14" font-size="14">❄</text><text x="180" y="14" class="t" font-size="12">Frozen tools</text>
  </g>
  <rect x="16" y="42" width="1368" height="408" rx="12" fill="#FFF8EC" stroke="#E0D2B8" filter="url(#sh)"/>
  <text x="32" y="68" class="t tb" font-size="15">(a) Inference — Dual-Stream Forensic Reasoning</text>

  <g filter="url(#sh)">
    {chip(36, 86, 118, 90, "input.png", "#7A8A6A")}
    <text x="95" y="196" class="t tb" font-size="11" text-anchor="middle">Input image I</text>
  </g>
  <rect x="36" y="208" width="118" height="52" rx="5" fill="#D6E6F5" stroke="#5B7A9D"/>
  <text x="95" y="230" class="t tb" font-size="11" text-anchor="middle">Dual-stream</text>
  <text x="95" y="248" class="t" font-size="10" text-anchor="middle" fill="#555">cues → path</text>

  <rect x="36" y="272" width="118" height="72" rx="6" fill="#D8F0D8" stroke="#5A9A5A"/>
  <text x="95" y="296" class="t tb" font-size="11" text-anchor="middle">High-level</text>
  <text x="95" y="314" class="t" font-size="10" text-anchor="middle" fill="#2A7A3A">physics / sense</text>
  <text x="95" y="332" class="t" font-size="10" text-anchor="middle" fill="#555">→ crop region</text>

  <rect x="36" y="354" width="118" height="72" rx="6" fill="#FAD7C5" stroke="#C48B6A"/>
  <text x="95" y="378" class="t tb" font-size="11" text-anchor="middle">Low-level</text>
  <text x="95" y="396" class="t" font-size="10" text-anchor="middle" fill="#6A4030">signal anomaly</text>
  <text x="95" y="414" class="t" font-size="10" text-anchor="middle" fill="#555">→ forensic tools</text>

  <line x1="154" y1="130" x2="186" y2="160" stroke="#4A6FA5" stroke-width="1.4" marker-end="url(#a)"/>
  <rect x="186" y="86" width="228" height="342" rx="8" fill="#F7D6C8" stroke="#C48B6A" stroke-width="2" filter="url(#sh)"/>
  <text x="300" y="114" class="t tb" font-size="14" text-anchor="middle">Policy Agent 🔥</text>
  <text x="300" y="136" class="t" font-size="12" text-anchor="middle" fill="#444">Qwen3-VL-8B + LoRA</text>
  <text x="300" y="156" class="t" font-size="10" text-anchor="middle" fill="#555">vision enc. frozen</text>

  <circle cx="300" cy="220" r="58" fill="none" stroke="#C48B6A" stroke-width="1.6" stroke-dasharray="5 3"/>
  <rect x="248" y="178" width="104" height="26" rx="5" fill="#FAD7C5" stroke="#C48B6A"/>
  <text x="300" y="196" class="t tb" font-size="11" text-anchor="middle">&lt;grounding&gt;</text>
  <rect x="248" y="210" width="104" height="26" rx="5" fill="#D8F0D8" stroke="#5A9A5A"/>
  <text x="300" y="228" class="t tb" font-size="11" text-anchor="middle">&lt;tool_call&gt;</text>
  <rect x="248" y="242" width="104" height="26" rx="5" fill="#D6E6F5" stroke="#5B7A9D"/>
  <text x="300" y="260" class="t tb" font-size="11" text-anchor="middle">&lt;answer&gt;</text>

  <rect x="204" y="298" width="192" height="112" rx="6" fill="#FAD7C5" stroke="#C48B6A" stroke-width="1.4"/>
  <text x="300" y="322" class="t tb" font-size="12" text-anchor="middle">Forensic loop</text>
  <text x="300" y="344" class="t" font-size="11" text-anchor="middle">experiment → reason</text>
  <text x="300" y="366" class="t" font-size="11" text-anchor="middle">→ scientific evidence</text>
  <text x="300" y="392" class="t tm" font-size="11" text-anchor="middle" fill="#6A5A40">dual paths switchable</text>

  <line x1="414" y1="200" x2="444" y2="160" stroke="#4A6FA5" stroke-width="1.4" marker-end="url(#a)"/>
  <line x1="414" y1="240" x2="444" y2="260" stroke="#4A6FA5" stroke-width="1.3" marker-end="url(#a)"/>
  <rect x="444" y="86" width="536" height="342" rx="8" fill="#FFFFFF" stroke="#D0C4B0" filter="url(#sh)"/>
  <text x="460" y="112" class="t tb" font-size="13">Example trajectories</text>

  <rect x="460" y="126" width="244" height="172" rx="6" fill="#EAF2FB" stroke="#B0C4D8"/>
  <text x="474" y="148" class="t tb" font-size="12" fill="#2A7A3A">High-level · crop</text>
  <text x="474" y="170" class="t" font-size="11" fill="#333">1 &lt;grounding&gt; box</text>
  <text x="474" y="190" class="t" font-size="11" fill="#333">2 magnify region</text>
  <text x="474" y="210" class="t" font-size="11" fill="#333">3 semantic check</text>
  <text x="474" y="232" class="t tb" font-size="11" fill="#5B7A9D">→ physics / common-sense</text>
  {chip(554, 246, 56, 40, "high_attn.png", "#5B7A9D")}

  <rect x="716" y="126" width="244" height="172" rx="6" fill="#F7D6C8" stroke="#C48B6A"/>
  <text x="730" y="148" class="t tb" font-size="12" fill="#B05050">Low-level · tools</text>
  <text x="730" y="170" class="t" font-size="11" fill="#333">1 &lt;tool_call&gt; T*</text>
  <text x="730" y="190" class="t" font-size="11" fill="#333">2 read heatmap</text>
  <text x="730" y="210" class="t" font-size="11" fill="#333">3 fuse evidence</text>
  <text x="730" y="232" class="t tb" font-size="11" fill="#C48B6A">→ signal artifacts</text>
  {chip(810, 246, 56, 40, "low_ela.png", "#5A9A5A")}

  <rect x="460" y="310" width="500" height="100" rx="6" fill="#F5F5F5" stroke="#B0B0B0" stroke-dasharray="4 2"/>
  <text x="474" y="336" class="t tb" font-size="12" fill="#5B7A9D">Answer · scientific evidence</text>
  <text x="474" y="360" class="t" font-size="11" fill="#222">ŷ ∈ {{authentic, forged}}  ·  {{ê}} objects  ·  trajectory o</text>
  <text x="474" y="386" class="t tm" font-size="11" fill="#555">traceable chain · multi-turn observations</text>
  <rect x="1000" y="86" width="366" height="342" rx="8" fill="#EAF2FB" stroke="#5B7A9D" filter="url(#sh)"/>
  <text x="1183" y="114" class="t tb" font-size="14" text-anchor="middle">Tool Bank ❄</text>
  <text x="1183" y="134" class="t" font-size="11" text-anchor="middle" fill="#555">T = {{T₁…T₂₂}} · 7 domains</text>

  <rect x="1016" y="150" width="160" height="48" rx="6" fill="#FFF" stroke="#5A9A5A"/>
  <text x="1096" y="170" class="t tb" font-size="11" text-anchor="middle">Compress. (4)</text>
  <text x="1096" y="186" class="t" font-size="10" text-anchor="middle" fill="#555">JPEG / ghost</text>
  <rect x="1188" y="150" width="160" height="48" rx="6" fill="#FFF" stroke="#5A9A5A"/>
  <text x="1268" y="170" class="t tb" font-size="11" text-anchor="middle">Noise (4)</text>
  <text x="1268" y="186" class="t" font-size="10" text-anchor="middle" fill="#555">sensor / PRNU</text>

  <rect x="1016" y="208" width="160" height="48" rx="6" fill="#FFF" stroke="#5A9A5A"/>
  <text x="1096" y="228" class="t tb" font-size="11" text-anchor="middle">Freq. / Stat. (3)</text>
  <text x="1096" y="244" class="t" font-size="10" text-anchor="middle" fill="#555">spectrum</text>
  <rect x="1188" y="208" width="160" height="48" rx="6" fill="#FFF" stroke="#5A9A5A"/>
  <text x="1268" y="228" class="t tb" font-size="11" text-anchor="middle">Struct. (3)</text>
  <text x="1268" y="244" class="t" font-size="10" text-anchor="middle" fill="#555">inconsistency</text>

  <rect x="1016" y="266" width="160" height="48" rx="6" fill="#FFF" stroke="#5A9A5A"/>
  <text x="1096" y="286" class="t tb" font-size="11" text-anchor="middle">Copy-Move (1)</text>
  <text x="1096" y="302" class="t" font-size="10" text-anchor="middle" fill="#555">duplication</text>
  <rect x="1188" y="266" width="160" height="48" rx="6" fill="#FFF" stroke="#5A9A5A"/>
  <text x="1268" y="286" class="t tb" font-size="11" text-anchor="middle">AI-Gen. (6)</text>
  <text x="1268" y="302" class="t" font-size="10" text-anchor="middle" fill="#555">AIGC cues</text>

  <rect x="1016" y="324" width="70" height="52" rx="5" fill="#FFF" stroke="#5A9A5A"/>
  {chip(1022, 328, 58, 44, "highpass.png", "#5A9A5A")}
  <text x="1051" y="392" class="t" font-size="10" text-anchor="middle" fill="#555">heatmap</text>

  <rect x="1096" y="324" width="252" height="86" rx="6" fill="#F5C6C8" stroke="#C47A8A"/>
  <text x="1222" y="352" class="t tb" font-size="12" text-anchor="middle">Found.Mod. (1)</text>
  <text x="1222" y="374" class="t" font-size="11" text-anchor="middle">DINOv3 L4 + PCA</text>
  <text x="1222" y="394" class="t" font-size="10" text-anchor="middle" fill="#555">Mahalanobis map</text>
  <rect x="16" y="466" width="680" height="286" rx="12" fill="#EAF2FB" stroke="#B0C4D8" filter="url(#sh)"/>
  <text x="32" y="496" class="t tb" font-size="15">(b1) Stage 1 · Trajectory Synthesis + SFT</text>

  <rect x="40" y="516" width="150" height="100" rx="6" fill="#FFF" stroke="#B0B0B0"/>
  <text x="52" y="542" class="t tb" font-size="11">1 Instance</text>
  <text x="52" y="562" class="t" font-size="11" fill="#333">MLLM + SAM</text>
  <text x="52" y="582" class="t" font-size="10" fill="#555">mask → objects</text>
  <text x="52" y="600" class="t tb" font-size="10" fill="#2A7A3A">labels / boxes</text>

  <rect x="202" y="516" width="150" height="100" rx="6" fill="#FFF" stroke="#B0B0B0"/>
  <text x="214" y="542" class="t tb" font-size="11">2 Tool eval</text>
  <text x="214" y="562" class="t" font-size="11" fill="#333">ΔAUC all 22</text>
  <text x="214" y="582" class="t" font-size="10" fill="#555">first / best / Top-K</text>
  <text x="214" y="600" class="t tb" font-size="10" fill="#B05050">drop if &lt;0.15</text>

  <rect x="364" y="516" width="150" height="100" rx="6" fill="#FFF" stroke="#B0B0B0"/>
  <text x="376" y="542" class="t tb" font-size="11">3 Teacher</text>
  <text x="376" y="562" class="t" font-size="11" fill="#333">235B-A22B</text>
  <text x="376" y="582" class="t" font-size="10" fill="#555">hit / irr. / GT</text>
  <text x="376" y="600" class="t tb" font-size="10" fill="#5B7A9D">auto-verify</text>

  <rect x="526" y="516" width="150" height="100" rx="6" fill="#FFF" stroke="#C48B6A"/>
  <text x="538" y="542" class="t tb" font-size="11">4 LoRA SFT</text>
  <text x="538" y="562" class="t" font-size="11" fill="#333">8B · projector</text>
  <text x="538" y="582" class="t" font-size="10" fill="#555">❄ vision enc.</text>
  <text x="538" y="600" class="t tb" font-size="10" fill="#C48B6A">🔥 gen tokens</text>

  <rect x="40" y="634" width="636" height="96" rx="6" fill="#D6E6F5" stroke="#5B7A9D"/>
  <text x="56" y="666" class="t tb" font-size="12">General Experience SFT · Forensics Curriculum Learning</text>
  <text x="56" y="692" class="t" font-size="11" fill="#333">annotate → evaluate tools → teacher traj → LoRA on Qwen3-VL-8B</text>
  <text x="56" y="716" class="t" font-size="11" fill="#555">learns multi-turn tags; tool picking deferred to RL</text>
  <rect x="712" y="466" width="672" height="286" rx="12" fill="#F0EAF8" stroke="#D0C4E0" filter="url(#sh)"/>
  <text x="728" y="496" class="t tb" font-size="15">(b2) Stage 2 · Tool Prior GRPO + Evidence Reward</text>

  <rect x="728" y="516" width="200" height="86" rx="6" fill="#E7F2E9" stroke="#5A9A5A"/>
  <text x="828" y="546" class="t tb" font-size="12" text-anchor="middle">λ tool prior</text>
  <text x="828" y="570" class="t" font-size="11" text-anchor="middle" fill="#2A7A3A">≥0.7 Top-K · mid · self</text>
  <text x="828" y="590" class="t" font-size="10" text-anchor="middle" fill="#555">low-level only</text>

  <rect x="940" y="516" width="200" height="86" rx="6" fill="#FDECEC" stroke="#C47A8A"/>
  <text x="1040" y="546" class="t tb" font-size="12" text-anchor="middle">silent replace</text>
  <text x="1040" y="570" class="t" font-size="11" text-anchor="middle" fill="#B05050">env swaps tool</text>
  <text x="1040" y="590" class="t" font-size="10" text-anchor="middle" fill="#555">re-tokenize context</text>

  <rect x="1152" y="516" width="212" height="86" rx="6" fill="#F7D6C8" stroke="#C48B6A"/>
  <text x="1258" y="542" class="t tb tm" font-size="11" text-anchor="middle">r = w₁{r_sub('1', 11)}+w₂{r_sub('2', 11)}</text>
  <text x="1258" y="564" class="t tb tm" font-size="11" text-anchor="middle">+w₃{r_sub('3', 11)}+w₄{r_sub('fmt', 11)}</text>
  <text x="1258" y="586" class="t" font-size="10" text-anchor="middle" fill="#555">structured evidence</text>

  <rect x="728" y="616" width="150" height="58" rx="5" fill="#FFF" stroke="#5A9A5A"/>
  <text x="803" y="640" class="t tb tm" font-size="13" text-anchor="middle">{r_sub('1', 13)}</text>
  <text x="803" y="660" class="t" font-size="10" text-anchor="middle" fill="#555">class label</text>
  <rect x="892" y="616" width="150" height="58" rx="5" fill="#FFF" stroke="#5B7A9D"/>
  <text x="967" y="640" class="t tb tm" font-size="13" text-anchor="middle">{r_sub('2', 13)}</text>
  <text x="967" y="660" class="t" font-size="10" text-anchor="middle" fill="#555">localize F1</text>
  <rect x="1056" y="616" width="150" height="58" rx="5" fill="#FFF" stroke="#5B7A9D"/>
  <text x="1131" y="640" class="t tb tm" font-size="13" text-anchor="middle">{r_sub('3', 13)}</text>
  <text x="1131" y="660" class="t" font-size="10" text-anchor="middle" fill="#555">strat·evid·consist</text>
  <rect x="1220" y="616" width="144" height="58" rx="5" fill="#FFF" stroke="#C48B6A"/>
  <text x="1292" y="640" class="t tb tm" font-size="12" text-anchor="middle">{r_sub('fmt', 12)}</text>
  <text x="1292" y="660" class="t" font-size="10" text-anchor="middle" fill="#555">tag / call OK</text>

  <rect x="728" y="688" width="636" height="44" rx="5" fill="#FAD7C5" stroke="#C48B6A"/>
  <text x="1046" y="716" class="t tb" font-size="12" text-anchor="middle">🔥 GRPO · ToolAcc 41.8%→72.0% · strategy / evidence / consistency</text>

  <g transform="translate(24,770)">
    <rect width="12" height="12" rx="2" fill="#D6E6F5" stroke="#5B7A9D"/><text x="18" y="11" class="t" font-size="11">Vision / tools</text>
    <rect x="140" width="12" height="12" rx="2" fill="#FAD7C5" stroke="#C48B6A"/><text x="158" y="11" class="t" font-size="11">Policy / GRPO</text>
    <rect x="300" width="12" height="12" rx="2" fill="#EAF2FB" stroke="#B0C4D8"/><text x="318" y="11" class="t" font-size="11">SFT</text>
    <rect x="380" width="12" height="12" rx="2" fill="#F0EAF8" stroke="#D0C4E0"/><text x="398" y="11" class="t" font-size="11">RL</text>
  </g>
</svg>
'''


def write_svg_png():
    assert "<!--" not in SVG or True  # comments banned in final? skill says no HTML comments in SVG for QA - we have none as <!-- in f-string for python comments only... wait we have HTML comments in SVG!
    # Strip XML comments from SVG for cleanliness
    import re
    svg_clean = re.sub(r"<!--.*?-->", "", SVG, flags=re.S)
    svg_path = OUT / f"{STEM}.svg"
    svg_path.write_text(svg_clean, encoding="utf-8")
    png_path = OUT / f"{STEM}.png"
    html_path = OUT / "_render_atar_tmp.html"
    html_path.write_text(
        "<!DOCTYPE html><html><head><meta charset='utf-8'>"
        "<style>html,body{margin:0;background:#fff}img{display:block;width:2800px;height:1600px}</style>"
        f"</head><body><img src='{svg_path.as_uri()}' width='2800' height='1600'/></body></html>",
        encoding="utf-8",
    )
    chrome = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    subprocess.run(
        [chrome, "--headless=new", "--disable-gpu", f"--screenshot={png_path}",
         "--window-size=2800,1600", html_path.as_uri()],
        check=False, capture_output=True,
    )
    html_path.unlink(missing_ok=True)
    return svg_path, png_path


def write_native_pptx():
    SX, SY = 13.333 / W, 7.5 / H

    def X(v): return int(v * SX * 914400)
    def Y(v): return int(v * SY * 914400)
    def WW(v): return max(1, int(v * SX * 914400))
    def HH(v): return max(1, int(v * SY * 914400))

    def R(c):
        c = c.lstrip("#")
        if len(c) == 3:
            c = "".join(ch * 2 for ch in c)
        return RGBColor(int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16))

    def box(slide, xv, yv, wv, hv, fill, stroke, sw=1.2, dash=False):
        sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, X(xv), Y(yv), WW(wv), HH(hv))
        sh.fill.solid(); sh.fill.fore_color.rgb = R(fill)
        sh.line.color.rgb = R(stroke); sh.line.width = Pt(sw)
        try:
            sh.adjustments[0] = 0.07
        except Exception:
            pass
        if dash:
            ln = sh._element.spPr.find(qn("a:ln"))
            if ln is None:
                ln = etree.SubElement(sh._element.spPr, qn("a:ln"))
            etree.SubElement(ln, qn("a:prstDash")).set("val", "dash")
        return sh

    def _style(run, size, bold=False, italic=False, col="#222222", sub=False):
        run.font.name = "Helvetica"
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.italic = italic
        run.font.color.rgb = R(col)
        if sub:
            run._r.get_or_add_rPr().set("baseline", "-25000")

    def txt(slide, xv, yv, wv, hv, lines, align=PP_ALIGN.CENTER):
        b = slide.shapes.add_textbox(X(xv), Y(yv), WW(wv), HH(hv))
        tf = b.text_frame; tf.word_wrap = True
        first = True
        for item in lines:
            if isinstance(item, str):
                item = (item, 12, False, False, "#222222")
            text, size, bold, italic, col = item
            assert size >= 10, text
            p = tf.paragraphs[0] if first else tf.add_paragraph()
            first = False
            p.alignment = align
            r = p.add_run(); r.text = text
            _style(r, size, bold, italic, col)
        return b

    def txt_math(slide, xv, yv, wv, hv, segments, align=PP_ALIGN.CENTER, size=11, bold=True, italic=True, col="#222"):
        b = slide.shapes.add_textbox(X(xv), Y(yv), WW(wv), HH(hv))
        p = b.text_frame.paragraphs[0]
        p.alignment = align
        for seg_text, is_sub in segments:
            r = p.add_run(); r.text = seg_text
            _style(r, max(8, size - 3) if is_sub else size, bold, italic if is_sub or italic else False, col, sub=is_sub)
        return b

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    slide = prs.slides.add_slide(prs.slide_layouts[6])

    txt(slide, 24, 6, 980, 28,
        [("Fig. 1. ATAR — Agentic Tool-Augmented Reasoning for Explainable Image Forgery Detection", 16, True, False, "#222")],
        PP_ALIGN.LEFT)
    txt(slide, 1020, 8, 300, 22, [("🔥 Trainable/LoRA   ❄ Frozen", 11, False, False, "#555")], PP_ALIGN.LEFT)

    box(slide, 16, 42, 1368, 408, "#FFF8EC", "#E0D2B8")
    txt(slide, 32, 48, 900, 24,
        [("(a) Inference — Dual-Stream Forensic Reasoning", 14, True, False, "#222")], PP_ALIGN.LEFT)

    slide.shapes.add_picture(str(CHIPS / "input.png"), X(36), Y(86), WW(118), HH(90))
    txt(slide, 36, 182, 118, 18, [("Input image I", 11, True, False, "#222")])
    box(slide, 36, 208, 118, 52, "#D6E6F5", "#5B7A9D")
    txt(slide, 36, 214, 118, 40, [("Dual-stream", 11, True, False, "#222"), ("cues → path", 10, False, False, "#555")])
    box(slide, 36, 272, 118, 72, "#D8F0D8", "#5A9A5A")
    txt(slide, 36, 280, 118, 56, [("High-level", 11, True, False, "#222"), ("physics / sense", 10, False, False, "#2A7A3A"), ("→ crop region", 10, False, False, "#555")])
    box(slide, 36, 354, 118, 72, "#FAD7C5", "#C48B6A")
    txt(slide, 36, 362, 118, 56, [("Low-level", 11, True, False, "#222"), ("signal anomaly", 10, False, False, "#6A4030"), ("→ forensic tools", 10, False, False, "#555")])

    box(slide, 186, 86, 228, 342, "#F7D6C8", "#C48B6A", 2.0)
    txt(slide, 186, 94, 228, 56,
        [("Policy Agent 🔥", 14, True, False, "#222"), ("Qwen3-VL-8B + LoRA", 12, False, False, "#444"), ("vision enc. frozen", 10, False, False, "#555")])
    box(slide, 248, 178, 104, 26, "#FAD7C5", "#C48B6A")
    txt(slide, 248, 178, 104, 26, [("<grounding>", 11, True, False, "#222")])
    box(slide, 248, 210, 104, 26, "#D8F0D8", "#5A9A5A")
    txt(slide, 248, 210, 104, 26, [("<tool_call>", 11, True, False, "#222")])
    box(slide, 248, 242, 104, 26, "#D6E6F5", "#5B7A9D")
    txt(slide, 248, 242, 104, 26, [("<answer>", 11, True, False, "#222")])
    box(slide, 204, 298, 192, 112, "#FAD7C5", "#C48B6A", 1.4)
    txt(slide, 204, 308, 192, 90,
        [("Forensic loop", 12, True, False, "#222"), ("experiment → reason", 11, False, False, "#333"),
         ("→ scientific evidence", 11, False, False, "#333"), ("dual paths switchable", 11, True, True, "#6A5A40")])

    box(slide, 444, 86, 536, 342, "#FFFFFF", "#D0C4B0")
    txt(slide, 460, 94, 500, 22, [("Example trajectories", 13, True, False, "#222")], PP_ALIGN.LEFT)
    box(slide, 460, 126, 244, 172, "#EAF2FB", "#B0C4D8")
    txt(slide, 472, 132, 220, 100,
        [("High-level · crop", 12, True, False, "#2A7A3A"), ("1 <grounding> box", 11, False, False, "#333"),
         ("2 magnify region", 11, False, False, "#333"), ("3 semantic check", 11, False, False, "#333"),
         ("→ physics / common-sense", 11, True, False, "#5B7A9D")], PP_ALIGN.LEFT)
    slide.shapes.add_picture(str(CHIPS / "high_attn.png"), X(554), Y(246), WW(56), HH(40))
    box(slide, 716, 126, 244, 172, "#F7D6C8", "#C48B6A")
    txt(slide, 728, 132, 220, 100,
        [("Low-level · tools", 12, True, False, "#B05050"), ("1 <tool_call> T*", 11, False, False, "#333"),
         ("2 read heatmap", 11, False, False, "#333"), ("3 fuse evidence", 11, False, False, "#333"),
         ("→ signal artifacts", 11, True, False, "#C48B6A")], PP_ALIGN.LEFT)
    slide.shapes.add_picture(str(CHIPS / "low_ela.png"), X(810), Y(246), WW(56), HH(40))
    box(slide, 460, 310, 500, 100, "#F5F5F5", "#B0B0B0", dash=True)
    txt(slide, 474, 318, 472, 80,
        [("Answer · scientific evidence", 12, True, False, "#5B7A9D"),
         ("ŷ ∈ {authentic, forged}  ·  {ê} objects  ·  trajectory o", 11, False, False, "#222"),
         ("traceable chain · multi-turn observations", 11, True, True, "#555")], PP_ALIGN.LEFT)

    box(slide, 1000, 86, 366, 342, "#EAF2FB", "#5B7A9D")
    txt(slide, 1000, 94, 366, 40,
        [("Tool Bank ❄", 14, True, False, "#222"), ("T = {T1…T22} · 7 domains", 11, False, False, "#555")])
    tools = [
        (1016, 150, "Compress. (4)", "JPEG / ghost"),
        (1188, 150, "Noise (4)", "sensor / PRNU"),
        (1016, 208, "Freq. / Stat. (3)", "spectrum"),
        (1188, 208, "Struct. (3)", "inconsistency"),
        (1016, 266, "Copy-Move (1)", "duplication"),
        (1188, 266, "AI-Gen. (6)", "AIGC cues"),
    ]
    for x, y, a, b in tools:
        box(slide, x, y, 160, 48, "#FFFFFF", "#5A9A5A")
        txt(slide, x, y + 4, 160, 40, [(a, 11, True, False, "#222"), (b, 10, False, False, "#555")])
    box(slide, 1016, 324, 70, 52, "#FFFFFF", "#5A9A5A")
    slide.shapes.add_picture(str(CHIPS / "highpass.png"), X(1022), Y(328), WW(58), HH(44))
    box(slide, 1096, 324, 252, 86, "#F5C6C8", "#C47A8A")
    txt(slide, 1096, 336, 252, 70,
        [("Found.Mod. (1)", 12, True, False, "#222"), ("DINOv3 L4 + PCA", 11, False, False, "#333"),
         ("Mahalanobis map", 10, False, False, "#555")])

    box(slide, 16, 466, 680, 286, "#EAF2FB", "#B0C4D8")
    txt(slide, 32, 474, 640, 24, [("(b1) Stage 1 · Trajectory Synthesis + SFT", 14, True, False, "#222")], PP_ALIGN.LEFT)
    steps = [
        (40, "1 Instance", "MLLM + SAM", "mask → objects", "labels / boxes", "#2A7A3A"),
        (202, "2 Tool eval", "ΔAUC all 22", "first / best / Top-K", "drop if <0.15", "#B05050"),
        (364, "3 Teacher", "235B-A22B", "hit / irr. / GT", "auto-verify", "#5B7A9D"),
        (526, "4 LoRA SFT", "8B · projector", "❄ vision enc.", "🔥 gen tokens", "#C48B6A"),
    ]
    for x, t1, t2, t3, t4, col in steps:
        box(slide, x, 516, 150, 100, "#FFFFFF", "#C48B6A" if "LoRA" in t1 else "#B0B0B0")
        txt(slide, x + 8, 524, 134, 84,
            [(t1, 11, True, False, "#222"), (t2, 11, False, False, "#333"),
             (t3, 10, False, False, "#555"), (t4, 10, True, False, col)], PP_ALIGN.LEFT)
    box(slide, 40, 634, 636, 96, "#D6E6F5", "#5B7A9D")
    txt(slide, 56, 646, 600, 72,
        [("General Experience SFT · Forensics Curriculum Learning", 12, True, False, "#222"),
         ("annotate → evaluate tools → teacher traj → LoRA on Qwen3-VL-8B", 11, False, False, "#333"),
         ("learns multi-turn tags; tool picking deferred to RL", 11, False, False, "#555")], PP_ALIGN.LEFT)

    box(slide, 712, 466, 672, 286, "#F0EAF8", "#D0C4E0")
    txt(slide, 728, 474, 640, 24,
        [("(b2) Stage 2 · Tool Prior GRPO + Evidence Reward", 14, True, False, "#222")], PP_ALIGN.LEFT)
    box(slide, 728, 516, 200, 86, "#E7F2E9", "#5A9A5A")
    txt(slide, 728, 528, 200, 66,
        [("λ tool prior", 12, True, False, "#222"), ("≥0.7 Top-K · mid · self", 11, False, False, "#2A7A3A"),
         ("low-level only", 10, False, False, "#555")])
    box(slide, 940, 516, 200, 86, "#FDECEC", "#C47A8A")
    txt(slide, 940, 528, 200, 66,
        [("silent replace", 12, True, False, "#222"), ("env swaps tool", 11, False, False, "#B05050"),
         ("re-tokenize context", 10, False, False, "#555")])
    box(slide, 1152, 516, 212, 86, "#F7D6C8", "#C48B6A")
    txt_math(slide, 1156, 528, 204, 28,
             [("r = w", False), ("1", True), (" r", False), ("1", True), ("+w", False), ("2", True), (" r", False), ("2", True)],
             size=11, col="#222")
    txt_math(slide, 1156, 552, 204, 28,
             [("+w", False), ("3", True), (" r", False), ("3", True), ("+w", False), ("4", True), (" r", False), ("fmt", True)],
             size=11, col="#222")
    txt(slide, 1156, 576, 204, 20, [("structured evidence", 10, False, False, "#555")])

    cards = [
        (728, [("R", False), ("1", True)], "class label", "#5A9A5A"),
        (892, [("R", False), ("2", True)], "localize F1", "#5B7A9D"),
        (1056, [("R", False), ("3", True)], "strat·evid·consist", "#5B7A9D"),
        (1220, [("R", False), ("fmt", True)], "tag / call OK", "#C48B6A"),
    ]
    for x, segs, desc, st in cards:
        box(slide, x, 616, 150 if x < 1220 else 144, 58, "#FFFFFF", st)
        txt_math(slide, x, 620, 150 if x < 1220 else 144, 26, segs, size=13, col="#222")
        txt(slide, x, 646, 150 if x < 1220 else 144, 22, [(desc, 10, False, False, "#555")])

    box(slide, 728, 688, 636, 44, "#FAD7C5", "#C48B6A")
    txt(slide, 728, 688, 636, 44,
        [("🔥 GRPO · ToolAcc 41.8%→72.0% · strategy / evidence / consistency", 12, True, False, "#222")])

    out = OUT / f"{STEM}_editable.pptx"
    prs.save(out)
    prs.save(OUT / f"{STEM}.pptx")
    return out


def main():
    svg, png = write_svg_png()
    pptx = write_native_pptx()
    print(f"SVG:  {svg}")
    print(f"PNG:  {png} ({png.stat().st_size if png.exists() else 0})")
    print(f"PPTX: {pptx}")


if __name__ == "__main__":
    main()
