#!/usr/bin/env python3
"""Generate two-stage forgery demo figure (SVG + optional PNG)."""
from pathlib import Path

SVG = """<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="1180" height="640" viewBox="0 0 1180 640">
  <defs>
    <marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M0 0 L10 5 L0 10 z" fill="#4A6FA5"/>
    </marker>
    <filter id="sh"><feDropShadow dx="0" dy="1" stdDeviation="1.4" flood-opacity="0.07"/></filter>
    <style>
      .t{font-family:Helvetica,Arial,sans-serif;fill:#222}
      .b{font-weight:700}
      .i{font-style:italic}
    </style>
  </defs>
  <rect width="1180" height="640" fill="#FFFFFF"/>
  <text x="28" y="30" class="t b" font-size="14">Fig. 1. Two-stage forgery detection, localization, and region-aware explanation (skill demo).</text>

  <!-- Legend -->
  <g transform="translate(860,12)">
    <text x="0" y="12" class="t b" font-size="11">Legend</text>
    <text x="0" y="32" font-size="14">🔥</text><text x="22" y="32" class="t" font-size="11">Trainable</text>
    <text x="100" y="32" font-size="14">❄</text><text x="122" y="32" class="t" font-size="11">Frozen</text>
    <text x="190" y="32" font-size="14">⚙</text><text x="212" y="32" class="t" font-size="11">LoRA</text>
  </g>

  <!-- ========== (a) Stage 1 card ========== -->
  <rect x="24" y="52" width="1132" height="280" rx="12" fill="#FFF8EC" stroke="#E0D2B8" filter="url(#sh)"/>
  <text x="44" y="78" class="t b" font-size="15">(a) Stage 1: Forgery Detection &amp; Localization Training</text>

  <!-- Input image fake baseball -->
  <g transform="translate(48,100)">
    <rect width="100" height="72" rx="4" fill="#B8C8A8" stroke="#7A8A6A"/>
    <rect x="10" y="40" width="18" height="28" fill="#2A4A8A"/>
    <rect x="40" y="38" width="16" height="30" fill="#C8C8C8"/>
    <rect x="70" y="36" width="16" height="32" fill="#333"/>
    <circle cx="55" cy="28" r="6" fill="#FFF" stroke="#888"/>
    <text x="50" y="92" class="t" font-size="10" text-anchor="middle" fill="#555">Input image</text>
  </g>

  <!-- ViT -->
  <rect x="180" y="108" width="120" height="88" rx="8" fill="#D6E6F5" stroke="#5B7A9D" stroke-width="1.3"/>
  <text x="240" y="132" class="t b" font-size="13" text-anchor="middle">ViT Encoder</text>
  <text x="240" y="152" class="t" font-size="11" text-anchor="middle">Blocks 0–23</text>
  <text x="240" y="174" class="t" font-size="16" text-anchor="middle">🔥</text>
  <line x1="148" y1="136" x2="180" y2="150" stroke="#4A6FA5" stroke-width="1.3" marker-end="url(#a)"/>

  <!-- CLS path -->
  <rect x="330" y="100" width="44" height="36" rx="4" fill="#F7D6C8" stroke="#C48B6A"/>
  <text x="352" y="122" class="t b i" font-size="11" text-anchor="middle">&lt;CLS&gt;</text>
  <line x1="300" y1="140" x2="330" y2="120" stroke="#4A6FA5" stroke-width="1.2" marker-end="url(#a)"/>
  <rect x="400" y="98" width="70" height="40" rx="6" fill="#D6E6F5" stroke="#5B7A9D"/>
  <text x="435" y="116" class="t b" font-size="12" text-anchor="middle">FC</text>
  <text x="435" y="130" class="t" font-size="11" text-anchor="middle">🔥</text>
  <line x1="374" y1="118" x2="400" y2="118" stroke="#4A6FA5" stroke-width="1.2" marker-end="url(#a)"/>

  <!-- class outputs -->
  <g transform="translate(500,88)">
    <rect width="150" height="60" rx="6" fill="#FFFFFF" stroke="#B0B0B0"/>
    <text x="10" y="18" class="t b" font-size="10">Classification</text>
    <text x="10" y="34" class="t" font-size="9" fill="#2A7A3A">real</text>
    <text x="10" y="48" class="t" font-size="9" fill="#B05050">full_syn / object-tampered</text>
  </g>
  <line x1="470" y1="118" x2="500" y2="118" stroke="#4A6FA5" stroke-width="1.2" marker-end="url(#a)"/>
  <text x="420" y="84" class="t b" font-size="11" fill="#6A5A40">Classification branch</text>

  <!-- SEG / Attention / SAM -->
  <text x="420" y="185" class="t b" font-size="11" fill="#6A5A40">Segmentation branch</text>
  <rect x="330" y="198" width="100" height="48" rx="6" fill="#FAD7C5" stroke="#C48B6A"/>
  <text x="380" y="218" class="t b" font-size="11" text-anchor="middle">Attention</text>
  <text x="380" y="234" class="t" font-size="10" text-anchor="middle">Module 🔥</text>
  <line x1="240" y1="196" x2="330" y2="220" stroke="#4A6FA5" stroke-width="1.2" marker-end="url(#a)"/>

  <rect x="460" y="206" width="44" height="32" rx="4" fill="#F5C6C8" stroke="#C47A8A"/>
  <text x="482" y="226" class="t b i" font-size="10" text-anchor="middle">&lt;SEG&gt;</text>
  <line x1="430" y1="222" x2="460" y2="222" stroke="#4A6FA5" stroke-width="1.2" marker-end="url(#a)"/>

  <!-- SAM box -->
  <rect x="540" y="175" width="280" height="110" rx="8" fill="#EAF2FB" stroke="#A8BFD4" stroke-dasharray="5 3"/>
  <text x="680" y="196" class="t b" font-size="12" text-anchor="middle">Segment Anything (SAM)</text>
  <rect x="560" y="210" width="100" height="52" rx="6" fill="#D6E6F5" stroke="#5B7A9D"/>
  <text x="610" y="232" class="t b" font-size="11" text-anchor="middle">Encoder</text>
  <text x="610" y="250" class="t" font-size="12" text-anchor="middle">❄</text>
  <rect x="700" y="210" width="100" height="52" rx="6" fill="#D6E6F5" stroke="#5B7A9D"/>
  <text x="750" y="232" class="t b" font-size="11" text-anchor="middle">Decoder</text>
  <text x="750" y="250" class="t" font-size="12" text-anchor="middle">🔥</text>
  <line x1="504" y1="222" x2="560" y2="230" stroke="#4A6FA5" stroke-width="1.2" marker-end="url(#a)"/>
  <line x1="660" y1="236" x2="700" y2="236" stroke="#4A6FA5" stroke-width="1.2" marker-end="url(#a)"/>
  <!-- image to SAM encoder -->
  <path d="M98 172 L98 300 L560 300 L560 262" fill="none" stroke="#4A6FA5" stroke-width="1.1" stroke-dasharray="3 2" marker-end="url(#a)"/>

  <!-- mask out -->
  <g transform="translate(860,200)">
    <rect width="72" height="72" rx="4" fill="#111"/>
    <ellipse cx="36" cy="40" rx="18" ry="28" fill="#EEE"/>
    <text x="36" y="92" class="t" font-size="10" text-anchor="middle" fill="#555">Mask M</text>
  </g>
  <line x1="800" y1="236" x2="860" y2="236" stroke="#4A6FA5" stroke-width="1.3" marker-end="url(#a)"/>

  <!-- ========== (b) Stage 2 ========== -->
  <rect x="24" y="352" width="1132" height="260" rx="12" fill="#F0EAF8" stroke="#D0C4E0" filter="url(#sh)"/>
  <text x="44" y="378" class="t b" font-size="15">(b) Stage 2: Region-Aware LLM Explanation Generation</text>

  <!-- mask + image -->
  <g transform="translate(48,410)">
    <rect width="64" height="48" rx="3" fill="#111"/>
    <ellipse cx="32" cy="28" rx="14" ry="20" fill="#EEE"/>
    <text x="32" y="66" class="t" font-size="9" text-anchor="middle" fill="#555">Mask</text>
  </g>
  <g transform="translate(130,410)">
    <rect width="64" height="48" rx="3" fill="#B8C8A8" stroke="#7A8A6A"/>
    <text x="32" y="66" class="t" font-size="9" text-anchor="middle" fill="#555">Image</text>
  </g>

  <!-- fusion -->
  <rect x="220" y="400" width="200" height="80" rx="8" fill="#D6E6F5" stroke="#5B7A9D"/>
  <text x="320" y="426" class="t b" font-size="12" text-anchor="middle">CLIP Region-Aware Fusion</text>
  <text x="320" y="446" class="t i" font-size="11" text-anchor="middle">(1−α)·Region + α·Global</text>
  <text x="320" y="466" class="t" font-size="12" text-anchor="middle">❄</text>
  <line x1="112" y1="434" x2="220" y2="430" stroke="#4A6FA5" stroke-width="1.2" marker-end="url(#a)"/>
  <line x1="194" y1="434" x2="220" y2="440" stroke="#4A6FA5" stroke-width="1.2" marker-end="url(#a)"/>

  <!-- visual tokens -->
  <rect x="450" y="418" width="28" height="22" rx="3" fill="#F5C6C8" stroke="#C47A8A"/>
  <rect x="484" y="418" width="28" height="22" rx="3" fill="#D8F0D8" stroke="#5A9A5A"/>
  <rect x="450" y="448" width="28" height="22" rx="3" fill="#F7D6C8" stroke="#C48B6A"/>
  <rect x="484" y="448" width="28" height="22" rx="3" fill="#C8E8C8" stroke="#5A9A5A"/>
  <text x="481" y="490" class="t" font-size="9" text-anchor="middle" fill="#555">region / global toks</text>
  <line x1="420" y1="440" x2="450" y2="440" stroke="#4A6FA5" stroke-width="1.2" marker-end="url(#a)"/>

  <!-- LLM -->
  <rect x="550" y="405" width="130" height="90" rx="8" fill="#EAF2FB" stroke="#5B7A9D"/>
  <text x="615" y="438" class="t b" font-size="14" text-anchor="middle">LLM</text>
  <text x="615" y="460" class="t" font-size="13" text-anchor="middle">⚙ LoRA</text>
  <text x="615" y="480" class="t" font-size="11" text-anchor="middle">🔥 adapters</text>
  <line x1="512" y1="440" x2="550" y2="450" stroke="#4A6FA5" stroke-width="1.2" marker-end="url(#a)"/>

  <!-- prompt -->
  <rect x="700" y="400" width="220" height="48" rx="6" fill="#FFFFFF" stroke="#B0B0B0"/>
  <text x="710" y="418" class="t b" font-size="10">Input prompt</text>
  <text x="710" y="434" class="t" font-size="9" fill="#444">"…identify altered areas and explain why."</text>
  <line x1="680" y1="424" x2="700" y2="424" stroke="#4A6FA5" stroke-width="1.1" marker-end="url(#a)"/>

  <!-- output -->
  <rect x="700" y="460" width="420" height="120" rx="8" fill="#FFFFFF" stroke="#9A8AB0" stroke-dasharray="4 3"/>
  <text x="712" y="480" class="t b" font-size="11">Output explanation</text>
  <text x="712" y="500" class="t b" font-size="10" fill="#B04040">&lt;Tampered position&gt;</text>
  <text x="712" y="516" class="t" font-size="9" fill="#444">Central-left, home-plate area in a baseball scene.</text>
  <text x="712" y="536" class="t b" font-size="10" fill="#B04040">Tampered content</text>
  <text x="712" y="552" class="t" font-size="9" fill="#444">Batter in blue jersey; pose / boundary inconsistent with catcher.</text>
  <text x="712" y="570" class="t b" font-size="10" fill="#B04040">Visual inconsistencies</text>
  <line x1="615" y1="495" x2="615" y2="520" stroke="#4A6FA5" stroke-width="1.1"/>
  <line x1="615" y1="520" x2="700" y2="520" stroke="#4A6FA5" stroke-width="1.1" marker-end="url(#a)"/>

  <!-- stage connector -->
  <path d="M896 272 L896 340 L320 340 L320 400" fill="none" stroke="#888" stroke-width="1.2" stroke-dasharray="5 3" marker-end="url(#a)"/>
  <text x="920" y="310" class="t" font-size="10" fill="#666">M, labels → Stage 2</text>
</svg>
"""

def main(out_dir: Path | None = None) -> None:
    out_dir = Path(out_dir) if out_dir else Path(__file__).resolve().parent
    out_dir.mkdir(parents=True, exist_ok=True)
    svg_path = out_dir / "figure-two-stage-v3.svg"
    png_path = out_dir / "figure-two-stage-v3.png"
    svg_path.write_text(SVG, encoding="utf-8")
    print(f"wrote {svg_path}")
    try:
        import cairosvg
    except ImportError:
        print("cairosvg not installed; skip PNG (pip install cairosvg)")
        return
    cairosvg.svg2png(url=str(svg_path), write_to=str(png_path), scale=2)
    print(f"wrote {png_path}")

if __name__ == "__main__":
    main()
