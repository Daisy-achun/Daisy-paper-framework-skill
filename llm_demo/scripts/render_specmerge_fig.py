#!/usr/bin/env python3
"""Fig.1 SpecMerge — Type B network rail (NOT agent-loop layout).

Deliberately different composition from Band-Routing / RoT Type-A figures:
  L→R module rail + right dashed Arbitration inset + thin bottom training strip.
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
W, H = 1400, 720


def uri(name: str) -> str:
    return "data:image/png;base64," + base64.b64encode((CHIPS / name).read_bytes()).decode()


def chip(x, y, w, h, name, stroke="#7A8A6A"):
    return (
        f'<rect x="{x-1}" y="{y-1}" width="{w+2}" height="{h+2}" rx="3" fill="#FFF" stroke="{stroke}" stroke-width="1.2"/>'
        f'<image href="{uri(name)}" x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice"/>'
    )


def Lsub(base: str, sub: str, main=12):
    s = max(8, main - 3)
    return f'{base}<tspan baseline-shift="sub" font-size="{s}" font-style="italic">{sub}</tspan>'


SVG = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <defs>
    <marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M0 0 L10 5 L0 10 z" fill="#4A6FA5"/>
    </marker>
    <marker id="ad" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M0 0 L10 5 L0 10 z" fill="#C48B6A"/>
    </marker>
    <filter id="sh"><feDropShadow dx="0" dy="1" stdDeviation="1.2" flood-opacity="0.08"/></filter>
    <style>.t{{font-family:Helvetica,Arial,sans-serif;fill:#222}}.tb{{font-weight:700}}.tm{{font-style:italic}}</style>
  </defs>
  <rect width="{W}" height="{H}" fill="#FFFFFF"/>

  <text x="24" y="30" class="t tb" font-size="18">Fig. 1. SpecMerge: Parallel Speculative Decoding with Cross-Draft Arbitration</text>
  <g transform="translate(980,12)">
    <text x="0" y="14" font-size="14">🔥</text><text x="20" y="14" class="t" font-size="12">Trainable</text>
    <text x="110" y="14" font-size="14">❄</text><text x="130" y="14" class="t" font-size="12">Frozen</text>
    <rect x="210" y="4" width="12" height="12" rx="2" fill="#FAD7C5" stroke="#C48B6A"/><text x="228" y="14" class="t" font-size="12">Novel</text>
  </g>
  <rect x="16" y="48" width="1000" height="430" rx="12" fill="#FFF8EC" stroke="#E0D2B8" filter="url(#sh)"/>
  <text x="32" y="76" class="t tb" font-size="15">(a) Inference rail — prompt → drafts → verify → merge</text>
  <rect x="36" y="100" width="170" height="340" rx="8" fill="#D6E6F5" stroke="#5B7A9D" filter="url(#sh)"/>
  <text x="121" y="130" class="t tb" font-size="13" text-anchor="middle">1 · Prompt</text>
  <text x="121" y="152" class="t" font-size="11" text-anchor="middle" fill="#444">Encoder ❄</text>
  {chip(56, 170, 130, 84, "sm_prompt.png", "#5B7A9D")}
  <text x="121" y="278" class="t tb tm" font-size="12" text-anchor="middle">{Lsub('h', '0', 12)}</text>
  <text x="121" y="302" class="t" font-size="11" text-anchor="middle" fill="#555">prefix state</text>
  <rect x="52" y="320" width="138" height="96" rx="6" fill="#FFF" stroke="#5B7A9D"/>
  <text x="121" y="348" class="t tb" font-size="11" text-anchor="middle">Shared vocab</text>
  <text x="121" y="372" class="t" font-size="11" text-anchor="middle" fill="#555">backbone frozen</text>
  <text x="121" y="396" class="t" font-size="10" text-anchor="middle" fill="#555">context x</text>

  <line x1="206" y1="270" x2="236" y2="270" stroke="#4A6FA5" stroke-width="1.6" marker-end="url(#a)"/>
  <rect x="236" y="100" width="210" height="340" rx="8" fill="#EAF2FB" stroke="#B0C4D8" filter="url(#sh)"/>
  <text x="341" y="130" class="t tb" font-size="13" text-anchor="middle">2 · Draft Bank 🔥</text>
  <text x="341" y="152" class="t" font-size="11" text-anchor="middle" fill="#444">K small LMs · parallel</text>
  {chip(276, 168, 130, 72, "sm_drafts.png", "#5B7A9D")}
  <rect x="256" y="256" width="170" height="36" rx="5" fill="#FFF" stroke="#5A9A5A"/>
  <text x="341" y="280" class="t tb tm" font-size="12" text-anchor="middle">{Lsub('ỹ', '(1)', 12)} … {Lsub('ỹ', '(K)', 12)}</text>
  <rect x="256" y="304" width="170" height="110" rx="6" fill="#FFF" stroke="#B0C4D8"/>
  <text x="341" y="332" class="t tb" font-size="12" text-anchor="middle">same decode step</text>
  <text x="341" y="356" class="t" font-size="11" text-anchor="middle" fill="#555">no serial draft wait</text>
  <text x="341" y="380" class="t" font-size="11" text-anchor="middle" fill="#555">LoRA on draft only</text>
  <text x="341" y="404" class="t" font-size="10" text-anchor="middle" fill="#555">K = 3~8</text>

  <line x1="446" y1="270" x2="476" y2="270" stroke="#4A6FA5" stroke-width="1.6" marker-end="url(#a)"/>
  <rect x="476" y="100" width="210" height="340" rx="8" fill="#E7F2E9" stroke="#5A9A5A" filter="url(#sh)"/>
  <text x="581" y="130" class="t tb" font-size="13" text-anchor="middle">3 · Target ❄</text>
  <text x="581" y="152" class="t" font-size="11" text-anchor="middle" fill="#444">Verifier LLM</text>
  {chip(516, 168, 130, 72, "sm_verify.png", "#5A9A5A")}
  <rect x="496" y="256" width="170" height="36" rx="5" fill="#FFF" stroke="#5A9A5A"/>
  <text x="581" y="280" class="t tb tm" font-size="12" text-anchor="middle">{Lsub('p', 'tgt', 12)} accept map</text>
  <rect x="496" y="304" width="170" height="110" rx="6" fill="#FFF" stroke="#5A9A5A"/>
  <text x="581" y="332" class="t tb" font-size="12" text-anchor="middle">token-wise check</text>
  <text x="581" y="356" class="t" font-size="11" text-anchor="middle" fill="#555">green = accept</text>
  <text x="581" y="380" class="t" font-size="11" text-anchor="middle" fill="#555">red = conflict</text>
  <text x="581" y="404" class="t" font-size="10" text-anchor="middle" fill="#555">parallel over K</text>

  <line x1="686" y1="270" x2="716" y2="270" stroke="#4A6FA5" stroke-width="1.6" marker-end="url(#a)"/>
  <rect x="716" y="100" width="280" height="340" rx="8" fill="#F0EAF8" stroke="#D0C4E0" filter="url(#sh)"/>
  <text x="856" y="130" class="t tb" font-size="13" text-anchor="middle">4 · Output y</text>
  <text x="856" y="152" class="t" font-size="11" text-anchor="middle" fill="#444">merged sequence</text>
  <rect x="736" y="170" width="240" height="70" rx="6" fill="#FFF" stroke="#D0C4E0"/>
  <text x="856" y="200" class="t tb" font-size="12" text-anchor="middle">accept · rewrite · fallback</text>
  <text x="856" y="224" class="t" font-size="11" text-anchor="middle" fill="#555">per position t</text>
  <rect x="736" y="256" width="110" height="80" rx="6" fill="#E7F2E9" stroke="#5A9A5A"/>
  <text x="791" y="290" class="t tb tm" font-size="13" text-anchor="middle">{Lsub('ρ', 'acc', 13)}</text>
  <text x="791" y="316" class="t" font-size="10" text-anchor="middle" fill="#555">accept rate</text>
  <rect x="866" y="256" width="110" height="80" rx="6" fill="#EAF2FB" stroke="#5B7A9D"/>
  <text x="921" y="290" class="t tb" font-size="13" text-anchor="middle">speedup</text>
  <text x="921" y="316" class="t" font-size="10" text-anchor="middle" fill="#555">vs autoregress</text>
  <rect x="736" y="352" width="240" height="68" rx="6" fill="#FFF" stroke="#D0C4E0"/>
  <text x="856" y="380" class="t tb" font-size="12" text-anchor="middle">final tokens ŷ</text>
  <text x="856" y="404" class="t" font-size="11" text-anchor="middle" fill="#555">quality ≈ target-only</text>
  <path d="M960 220 C1000 200, 1010 180, 1030 170" fill="none" stroke="#C48B6A" stroke-width="1.5" stroke-dasharray="5 3" marker-end="url(#ad)"/>
  <rect x="1030" y="48" width="354" height="430" rx="12" fill="#FFF" stroke="#C48B6A" stroke-width="2" stroke-dasharray="7 4" filter="url(#sh)"/>
  <rect x="1046" y="66" width="322" height="44" rx="6" fill="#F7D6C8" stroke="#C48B6A"/>
  <text x="1207" y="94" class="t tb" font-size="14" text-anchor="middle">Arbitration 🔥 novel</text>

  {chip(1127, 128, 120, 72, "sm_arb.png", "#C48B6A")}
  <text x="1207" y="220" class="t" font-size="11" text-anchor="middle" fill="#555">cross-draft attn @ t</text>

  <rect x="1046" y="236" width="322" height="100" rx="6" fill="#FAD7C5" stroke="#C48B6A"/>
  <text x="1207" y="264" class="t tb tm" font-size="12" text-anchor="middle">{Lsub('a', 't', 12)} = softmax(W [ {Lsub('h', 't', 12)} ; {{e}} ])</text>
  <text x="1207" y="292" class="t" font-size="11" text-anchor="middle" fill="#333">attend over K draft embeds</text>
  <text x="1207" y="316" class="t" font-size="11" text-anchor="middle" fill="#333">emit ŷₜ or target step</text>

  <rect x="1046" y="350" width="150" height="100" rx="6" fill="#E7F2E9" stroke="#5A9A5A"/>
  <text x="1121" y="386" class="t tb" font-size="12" text-anchor="middle">Agree</text>
  <text x="1121" y="412" class="t" font-size="11" text-anchor="middle" fill="#555">take draft token</text>
  <rect x="1218" y="350" width="150" height="100" rx="6" fill="#FDECEC" stroke="#C47A8A"/>
  <text x="1293" y="386" class="t tb" font-size="12" text-anchor="middle">Conflict</text>
  <text x="1293" y="412" class="t" font-size="11" text-anchor="middle" fill="#555">arb / fallback</text>
  <rect x="16" y="496" width="1368" height="190" rx="12" fill="#F0EAF8" stroke="#D0C4E0" filter="url(#sh)"/>
  <text x="32" y="526" class="t tb" font-size="15">(b) Training — distill drafts, then supervise Arbitration</text>

  <rect x="40" y="548" width="420" height="114" rx="8" fill="#EAF2FB" stroke="#B0C4D8"/>
  <text x="56" y="578" class="t tb" font-size="13">Stage 1 · Draft Distill 🔥</text>
  <text x="56" y="606" class="t tm" font-size="12" fill="#333">{Lsub('L', 'distill', 12)} = Σₖ KL( {Lsub('p', 'tgt', 12)} ∥ {Lsub('p', 'draft', 12)} )</text>
  <text x="56" y="636" class="t" font-size="11" fill="#555">teacher = frozen target · K drafts</text>

  <rect x="480" y="548" width="420" height="114" rx="8" fill="#F7D6C8" stroke="#C48B6A"/>
  <text x="496" y="578" class="t tb" font-size="13">Stage 2 · Arb-SFT 🔥</text>
  <text x="496" y="606" class="t tm" font-size="12" fill="#333">L = {Lsub('L', 'distill', 12)} + β {Lsub('L', 'arb', 12)}</text>
  <text x="496" y="636" class="t" font-size="11" fill="#555">loss only on conflict positions</text>

  <rect x="920" y="548" width="444" height="114" rx="8" fill="#E7F2E9" stroke="#5A9A5A"/>
  <text x="936" y="578" class="t tb" font-size="13">Optional · accept reward</text>
  <text x="936" y="606" class="t" font-size="12" fill="#333">light REINFORCE on Arbitration</text>
  <text x="936" y="636" class="t tm" font-size="11" fill="#555">max {Lsub('ρ', 'acc', 11)} · penalize fallbacks</text>

  <g transform="translate(24,702)">
    <rect width="12" height="12" rx="2" fill="#D6E6F5" stroke="#5B7A9D"/><text x="18" y="11" class="t" font-size="11">Frozen encode/verify</text>
    <rect x="180" width="12" height="12" rx="2" fill="#EAF2FB" stroke="#B0C4D8"/><text x="198" y="11" class="t" font-size="11">Drafts</text>
    <rect x="280" width="12" height="12" rx="2" fill="#F7D6C8" stroke="#C48B6A"/><text x="298" y="11" class="t" font-size="11">Arbitration (novel)</text>
    <rect x="460" width="12" height="12" rx="2" fill="#F0EAF8" stroke="#D0C4E0"/><text x="478" y="11" class="t" font-size="11">Train strip</text>
  </g>
</svg>
'''


def write_svg_png():
    assert "<!--" not in SVG
    svg = OUT / "specmerge_framework.svg"
    png = OUT / "specmerge_framework.png"
    svg.write_text(SVG, encoding="utf-8")
    html = OUT / "_render_tmp.html"
    html.write_text(
        "<!DOCTYPE html><html><body style='margin:0;background:#fff'>"
        f"<img src='{svg.as_uri()}' width='2800' height='1440' style='display:block'/>"
        "</body></html>",
        encoding="utf-8",
    )
    chrome = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    subprocess.run(
        [chrome, "--headless", "--disable-gpu", f"--screenshot={png}",
         "--window-size=2800,1440", html.as_uri()],
        check=False, capture_output=True,
    )
    html.unlink(missing_ok=True)
    return svg, png


def write_pptx():
    SX, SY = 13.333 / W, 7.5 / H

    def X(v): return int(v * SX * 914400)
    def Y(v): return int(v * SY * 914400)
    def WW(v): return int(v * SX * 914400)
    def HH(v): return int(v * SY * 914400)

    def R(c):
        c = c.lstrip("#")
        if len(c) == 3:
            c = "".join(ch * 2 for ch in c)
        return RGBColor(int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16))

    def box(slide, xv, yv, wv, hv, fill, stroke, sw=1.2, dash=False):
        sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, X(xv), Y(yv), WW(wv), HH(hv))
        sh.fill.solid(); sh.fill.fore_color.rgb = R(fill)
        sh.line.color.rgb = R(stroke); sh.line.width = Pt(sw)
        try: sh.adjustments[0] = 0.08
        except Exception: pass
        if dash:
            ln = sh._element.spPr.find(qn("a:ln"))
            if ln is None:
                ln = etree.SubElement(sh._element.spPr, qn("a:ln"))
            etree.SubElement(ln, qn("a:prstDash")).set("val", "dash")
        return sh

    def style(run, size, bold=False, italic=False, col="#222", sub=False):
        run.font.name = "Helvetica"; run.font.size = Pt(size)
        run.font.bold = bold; run.font.italic = italic
        run.font.color.rgb = R(col)
        if sub:
            run._r.get_or_add_rPr().set("baseline", "-25000")

    def txt(slide, xv, yv, wv, hv, lines, align=PP_ALIGN.CENTER):
        b = slide.shapes.add_textbox(X(xv), Y(yv), WW(wv), HH(hv))
        tf = b.text_frame; tf.word_wrap = True
        first = True
        for item in lines:
            text, size, bold, italic, col = item
            assert size >= 10
            p = tf.paragraphs[0] if first else tf.add_paragraph(); first = False
            p.alignment = align; p.space_before = Pt(0); p.space_after = Pt(0)
            r = p.add_run(); r.text = text; style(r, size, bold, italic, col)
        return b

    def math(slide, xv, yv, wv, hv, segs, size=12, bold=True, italic=True, col="#222", align=PP_ALIGN.CENTER):
        b = slide.shapes.add_textbox(X(xv), Y(yv), WW(wv), HH(hv))
        p = b.text_frame.paragraphs[0]; p.alignment = align
        for t, sub in segs:
            r = p.add_run(); r.text = t
            style(r, max(8, size - 3) if sub else size, bold, italic, col, sub)
        return b

    prs = Presentation()
    prs.slide_width = Inches(13.333); prs.slide_height = Inches(7.5)
    slide = prs.slides.add_slide(prs.slide_layouts[6])

    txt(slide, 24, 8, 1100, 28, [("Fig. 1. SpecMerge: Parallel Speculative Decoding with Cross-Draft Arbitration", 16, True, False, "#222")], PP_ALIGN.LEFT)
    txt(slide, 980, 10, 340, 22, [("🔥 Trainable  ❄ Frozen  ■ Novel", 11, False, False, "#555")], PP_ALIGN.LEFT)

    box(slide, 16, 48, 1000, 430, "#FFF8EC", "#E0D2B8")
    txt(slide, 32, 56, 900, 24, [("(a) Inference rail — prompt → drafts → verify → merge", 14, True, False, "#222")], PP_ALIGN.LEFT)

    # columns
    cols = [
        (36, "#D6E6F5", "#5B7A9D", "1 · Prompt", "Encoder ❄", "sm_prompt.png", [("h", False), ("0", True)], "prefix state"),
        (236, "#EAF2FB", "#B0C4D8", "2 · Draft Bank 🔥", "K small LMs · parallel", "sm_drafts.png", None, "ỹ⁽¹⁾…ỹ⁽ᴷ⁾"),
        (476, "#E7F2E9", "#5A9A5A", "3 · Target ❄", "Verifier LLM", "sm_verify.png", [("p", False), ("tgt", True)], "accept map"),
        (716, "#F0EAF8", "#D0C4E0", "4 · Output y", "merged sequence", None, None, "accept · rewrite · fallback"),
    ]
    for xv, fill, stroke, title, sub, chip_name, msegs, body in cols:
        box(slide, xv, 100, 170 if xv < 700 else 280, 340, fill, stroke)
        tw = 170 if xv < 700 else 280
        txt(slide, xv, 108, tw, 44, [(title, 13, True, False, "#222"), (sub, 11, False, False, "#444")])
        if chip_name:
            slide.shapes.add_picture(str(CHIPS / chip_name), X(xv + 20), Y(168), WW(130), HH(72))
        if msegs:
            math(slide, xv, 256, tw, 28, msegs, size=12, bold=True, italic=True, col="#222")
            txt(slide, xv, 286, tw, 24, [(body, 11, False, False, "#555")])
        elif xv == 236:
            math(slide, xv, 256, tw, 28, [("ỹ", False), ("(1)", True), (" … ỹ", False), ("(K)", True)], size=12)
            txt(slide, xv, 310, tw, 90, [("same decode step", 12, True, False, "#222"), ("no serial draft wait", 11, False, False, "#555"), ("LoRA on draft only", 11, False, False, "#555")], )
        elif xv == 716:
            txt(slide, xv + 20, 170, 240, 50, [("accept · rewrite · fallback", 12, True, False, "#222"), ("per position t", 11, False, False, "#555")])
            box(slide, 736, 256, 110, 80, "#E7F2E9", "#5A9A5A")
            math(slide, 736, 270, 110, 28, [("ρ", False), ("acc", True)], size=13)
            txt(slide, 736, 302, 110, 24, [("accept rate", 10, False, False, "#555")])
            box(slide, 866, 256, 110, 80, "#EAF2FB", "#5B7A9D")
            txt(slide, 866, 270, 110, 50, [("speedup", 13, True, False, "#222"), ("vs autoregress", 10, False, False, "#555")])
            box(slide, 736, 352, 240, 68, "#FFFFFF", "#D0C4E0")
            txt(slide, 736, 360, 240, 50, [("final tokens ŷ", 12, True, False, "#222"), ("quality ≈ target-only", 11, False, False, "#555")])
        if xv == 476:
            txt(slide, xv, 310, tw, 90, [("token-wise check", 12, True, False, "#222"), ("green = accept", 11, False, False, "#555"), ("red = conflict", 11, False, False, "#555")])

    # inset
    box(slide, 1030, 48, 354, 430, "#FFFFFF", "#C48B6A", 2.0, dash=True)
    box(slide, 1046, 66, 322, 44, "#F7D6C8", "#C48B6A")
    txt(slide, 1046, 66, 322, 44, [("Arbitration 🔥 novel", 14, True, False, "#222")])
    slide.shapes.add_picture(str(CHIPS / "sm_arb.png"), X(1127), Y(128), WW(120), HH(72))
    txt(slide, 1046, 208, 322, 20, [("cross-draft attn @ t", 11, False, False, "#555")])
    box(slide, 1046, 236, 322, 100, "#FAD7C5", "#C48B6A")
    math(slide, 1046, 248, 322, 28, [("a", False), ("t", True), (" = softmax(W[h", False), ("t", True), ("; {e}])", False)], size=11, col="#222")
    txt(slide, 1046, 280, 322, 44, [("attend over K draft embeds", 11, False, False, "#333"), ("emit ŷₜ or target step", 11, False, False, "#333")])
    box(slide, 1046, 350, 150, 100, "#E7F2E9", "#5A9A5A")
    txt(slide, 1046, 370, 150, 60, [("Agree", 12, True, False, "#222"), ("take draft token", 11, False, False, "#555")])
    box(slide, 1218, 350, 150, 100, "#FDECEC", "#C47A8A")
    txt(slide, 1218, 370, 150, 60, [("Conflict", 12, True, False, "#222"), ("arb / fallback", 11, False, False, "#555")])

    # train strip
    box(slide, 16, 496, 1368, 190, "#F0EAF8", "#D0C4E0")
    txt(slide, 32, 504, 1000, 24, [("(b) Training — distill drafts, then supervise Arbitration", 14, True, False, "#222")], PP_ALIGN.LEFT)
    box(slide, 40, 548, 420, 114, "#EAF2FB", "#B0C4D8")
    txt(slide, 56, 558, 380, 28, [("Stage 1 · Draft Distill 🔥", 13, True, False, "#222")], PP_ALIGN.LEFT)
    math(slide, 56, 592, 380, 28, [("L", False), ("distill", True), (" = Σₖ KL(p", False), ("tgt", True), (" ∥ p", False), ("draft", True), (")", False)], size=12, align=PP_ALIGN.LEFT, col="#333")
    txt(slide, 56, 628, 380, 24, [("teacher = frozen target · K drafts", 11, False, False, "#555")], PP_ALIGN.LEFT)
    box(slide, 480, 548, 420, 114, "#F7D6C8", "#C48B6A")
    txt(slide, 496, 558, 380, 28, [("Stage 2 · Arb-SFT 🔥", 13, True, False, "#222")], PP_ALIGN.LEFT)
    math(slide, 496, 592, 380, 28, [("L = L", False), ("distill", True), (" + β L", False), ("arb", True)], size=12, align=PP_ALIGN.LEFT, col="#333")
    txt(slide, 496, 628, 380, 24, [("loss only on conflict positions", 11, False, False, "#555")], PP_ALIGN.LEFT)
    box(slide, 920, 548, 444, 114, "#E7F2E9", "#5A9A5A")
    txt(slide, 936, 558, 400, 80, [("Optional · accept reward", 13, True, False, "#222"), ("light REINFORCE on Arbitration", 12, False, False, "#333"), ("max ρ_acc · penalize fallbacks", 11, False, False, "#555")], PP_ALIGN.LEFT)

    out = OUT / "specmerge_framework_editable.pptx"
    prs.save(out)
    prs.save(OUT / "specmerge_framework.pptx")
    return out


def main():
    svg, png = write_svg_png()
    pptx = write_pptx()
    print(svg)
    print(png, png.stat().st_size)
    print(pptx)


if __name__ == "__main__":
    main()
