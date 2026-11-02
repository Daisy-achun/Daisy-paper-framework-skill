#!/usr/bin/env python3
"""Curate ONE true method-framework figure crop per Zotero paper.

Rules:
- Prefer captions: overview / framework / architecture / pipeline / method
- Reject: dataset overview, samples, results, ablation, qualitative, tables
- Crop only the figure region (not body text), render @ 300 DPI
- Flat output folder: one PNG per paper
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sqlite3
import unicodedata
from dataclasses import dataclass
from pathlib import Path

import fitz

# Maintainer-only helper. Defaults via env; never hardcode personal paths.
ZOTERO_DB = Path(os.environ.get("ZOTERO_DB", Path.home() / "Zotero" / "zotero.sqlite"))
STORAGE = Path(os.environ.get("ZOTERO_STORAGE", Path.home() / "Zotero" / "storage"))
OUT = Path(
    os.environ.get(
        "ZOTERO_FIG_OUT",
        "references/zotero_framework_figs/framework_only",
    )
)
DPI = 300
MAX_SCAN = 14

VENUE_HINT_RE = re.compile(
    r"CVPR|ICCV|ECCV|NeurIPS|NIPS|ICLR|ICML|AAAI|ACM\s*MM|Multimedia|"
    r"WACV|BMVC|TPAMI|TIFS|Nature|ACL|EMNLP|NAACL",
    re.I,
)

CAPTION_RE = re.compile(
    r"(?:Fig(?:ure)?|图)\s*\.?\s*(\d+)\s*[:．.\s\-–—]*(.+)",
    re.I,
)

POS = re.compile(
    r"\b(overview|framework|architecture|pipeline|overall|"
    r"proposed\s+(?:method|framework|model|approach)|"
    r"our\s+(?:method|approach|model|framework|pipeline)|"
    r"system\s+overview|training\s+(?:pipeline|framework|overview)|"
    r"method\s+overview|model\s+architecture|high-level\s+overview|"
    r"推理|框架|流程|总体|结构图|方法概览|训练流程)\b",
    re.I,
)

NEG = re.compile(
    r"\b(dataset|benchmark|samples?|qualitative|quantitative|ablation|"
    r"comparison of|comparisons?|comparisions|results?|accuracy|AUC|"
    r"ROC|PR\s*curve|t-?SNE|confusion|failure\s+cases|visualization|"
    r"examples?|statistics|distribution|leaderboard|table|word\s*clouds?|"
    r"用户研究|数据集|样例|实验结果|消融|对比实验|"
    r"representative\s+samples|across\s+modalities|detection outputs|"
    r"reasoning comparisons|effect of|model outputs|zero-shot|"
    r"performance scales|collects mathematical web pages)\b",
    re.I,
)

SKIP_TITLE = re.compile(
    r"survey|introduction to|blueprint|cross-cultural|写作|综述(?!.*检测)|"
    r"historical\s+perspective",
    re.I,
)


def slug(s: str, n: int = 70) -> str:
    s = unicodedata.normalize("NFKD", s)
    s = re.sub(r"[^\w\u4e00-\u9fff\-]+", "_", s, flags=re.U).strip("_")
    return (s[:n] or "paper").strip("_")


@dataclass
class Paper:
    key: str
    title: str
    venue: str
    pdf: Path


def load_papers() -> list[Paper]:
    conn = sqlite3.connect(f"file:{ZOTERO_DB}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        """
        SELECT att.key AS att_key,
          (SELECT v.value FROM itemData d JOIN itemDataValues v ON d.valueID=v.valueID
             JOIN fields f ON d.fieldID=f.fieldID
            WHERE d.itemID=parent.itemID AND f.fieldName='title' LIMIT 1) AS title,
          COALESCE(
            (SELECT v.value FROM itemData d JOIN itemDataValues v ON d.valueID=v.valueID
               JOIN fields f ON d.fieldID=f.fieldID
              WHERE d.itemID=parent.itemID AND f.fieldName='proceedingsTitle' LIMIT 1),
            (SELECT v.value FROM itemData d JOIN itemDataValues v ON d.valueID=v.valueID
               JOIN fields f ON d.fieldID=f.fieldID
              WHERE d.itemID=parent.itemID AND f.fieldName='publicationTitle' LIMIT 1),
            (SELECT v.value FROM itemData d JOIN itemDataValues v ON d.valueID=v.valueID
               JOIN fields f ON d.fieldID=f.fieldID
              WHERE d.itemID=parent.itemID AND f.fieldName='conferenceName' LIMIT 1),
            ''
          ) AS venue
        FROM items att
        JOIN itemAttachments ia ON ia.itemID = att.itemID
        LEFT JOIN items parent ON parent.itemID = ia.parentItemID
        WHERE ia.contentType LIKE '%pdf%'
        """
    ).fetchall()
    conn.close()
    by_key = {r["att_key"]: r for r in rows if r["att_key"]}

    papers: list[Paper] = []
    seen: set[str] = set()
    for folder in sorted(STORAGE.iterdir()):
        if not folder.is_dir():
            continue
        pdfs = list(folder.glob("*.pdf"))
        if not pdfs:
            continue
        pdf = max(pdfs, key=lambda p: p.stat().st_size)
        if pdf.stat().st_size < 80_000:
            continue
        h = hashlib.md5(pdf.read_bytes()[:200_000]).hexdigest()
        if h in seen:
            continue
        seen.add(h)
        meta = by_key.get(folder.name)
        title = (meta["title"] if meta and meta["title"] else pdf.stem).strip()
        venue = ((meta["venue"] if meta else "") or "").strip()
        if SKIP_TITLE.search(title):
            continue
        papers.append(Paper(folder.name, title, venue, pdf))
    return papers


def caption_score(caption: str) -> float:
    c = caption.strip()
    if not c:
        return -10.0
    sc = 0.0
    if POS.search(c):
        sc += 10.0
    if NEG.search(c):
        sc -= 12.0
    if re.search(r"architecture|pipeline|framework|overview of (?:our|the|two)", c, re.I):
        sc += 4.0
    # "Overview of HydraFake dataset" should lose hard
    if re.search(r"overview of .{0,40}dataset", c, re.I):
        sc -= 14.0
    return sc


def find_captions(page: fitz.Page) -> list[tuple[float, str, fitz.Rect]]:
    """Return (score, caption_text, block_rect). Caption must START with Fig/图."""
    out = []
    blocks = page.get_text("dict")["blocks"]
    for b in blocks:
        if b.get("type") != 0:
            continue
        lines = []
        for line in b.get("lines", []):
            t = "".join(span.get("text", "") for span in line.get("spans", []))
            lines.append(t)
        text = " ".join(lines).strip()
        if not text:
            continue
        # Must be a real caption line, not body text mentioning "Figure 1"
        if not re.match(r"^(?:Fig(?:ure)?|图)\s*\.?\s*\d+", text, re.I):
            continue
        # Too long → likely OCR mashed body into caption block
        if len(text) > 420:
            text = text[:420]
        sc = caption_score(text)
        try:
            n = int(re.match(r"^(?:Fig(?:ure)?|图)\s*\.?\s*(\d+)", text, re.I).group(1))
            if n == 1:
                sc += 1.0
            elif n <= 3:
                sc += 1.5  # method figs often Fig.2/3 after teaser Fig.1
            elif n >= 7:
                sc -= 2.0
        except Exception:
            pass
        rect = fitz.Rect(b["bbox"])
        out.append((sc, text[:240], rect))
    return out


def page_vector_bonus(page: fitz.Page) -> float:
    try:
        n = len(page.get_drawings())
    except Exception:
        n = 0
    if n > 80:
        return 3.0
    if n > 30:
        return 1.5
    if n > 10:
        return 0.5
    return 0.0


def largest_image_rect(page: fitz.Page) -> fitz.Rect | None:
    """Union of large image bboxes on page."""
    infos = page.get_image_info(xrefs=True)
    rects = []
    for info in infos:
        bbox = info.get("bbox")
        if not bbox:
            continue
        r = fitz.Rect(bbox)
        if r.width * r.height < 8000:
            continue
        rects.append(r)
    if not rects:
        return None
    # prefer the largest single image; if several stacked, take union of top ones
    rects.sort(key=lambda r: r.width * r.height, reverse=True)
    top = rects[0]
    for r in rects[1:4]:
        if abs(r.y0 - top.y0) < page.rect.height * 0.35:
            top |= r
    return top


def drawing_bbox(page: fitz.Page) -> fitz.Rect | None:
    try:
        paths = page.get_drawings()
    except Exception:
        return None
    if len(paths) < 12:
        return None
    xs0, ys0, xs1, ys1 = [], [], [], []
    for p in paths:
        r = p.get("rect")
        if not r:
            continue
        rr = fitz.Rect(r)
        if rr.width * rr.height < 5:
            continue
        xs0.append(rr.x0); ys0.append(rr.y0); xs1.append(rr.x1); ys1.append(rr.y1)
    if not xs0:
        return None
    return fitz.Rect(min(xs0), min(ys0), max(xs1), max(ys1))


def crop_rect_for_caption(page: fitz.Page, cap_rect: fitz.Rect) -> fitz.Rect:
    """Figure usually sits above its caption."""
    page_r = page.rect
    # candidate: from near top / previous content down to caption
    img_r = largest_image_rect(page)
    draw_r = drawing_bbox(page)

    candidates = []
    if img_r and img_r.y1 <= cap_rect.y0 + 8:
        candidates.append(img_r)
    if draw_r and draw_r.y1 <= cap_rect.y0 + 20:
        candidates.append(draw_r)

    if candidates:
        fig = candidates[0]
        for c in candidates[1:]:
            fig |= c
    else:
        # fallback band above caption
        top = max(page_r.y0 + 36, cap_rect.y0 - page_r.height * 0.55)
        fig = fitz.Rect(page_r.x0 + 28, top, page_r.x1 - 28, cap_rect.y0 - 4)

    # expand slightly, clamp
    pad = 6
    fig = fitz.Rect(
        max(page_r.x0 + 8, fig.x0 - pad),
        max(page_r.y0 + 8, fig.y0 - pad),
        min(page_r.x1 - 8, fig.x1 + pad),
        min(cap_rect.y0 - 2, fig.y1 + pad),
    )
    # if too short, expand upward
    if fig.height < 120:
        fig.y0 = max(page_r.y0 + 20, cap_rect.y0 - 280)
    # if still includes almost full page of text, shrink to upper 55%
    if fig.height > page_r.height * 0.72:
        fig.y0 = max(fig.y0, cap_rect.y0 - page_r.height * 0.55)
    return fig


def pick_best_on_page(page: fitz.Page, page_index: int) -> tuple[float, str, fitz.Rect] | None:
    caps = find_captions(page)
    if not caps:
        return None
    caps.sort(reverse=True)
    best_sc, best_text, best_rect = caps[0]
    best_sc += page_vector_bonus(page)
    if page_index < 4:
        best_sc += 0.4
    # Require positive method keywords unless score still high from architecture
    if best_sc < 4.0:
        return None
    if not POS.search(best_text) and best_sc < 8.0:
        return None
    crop = crop_rect_for_caption(page, best_rect)
    return best_sc, best_text, crop


def normalize_clip(page: fitz.Page, clip: fitz.Rect) -> fitz.Rect:
    pr = page.rect
    r = fitz.Rect(clip)
    r.intersect(pr)
    if r.is_empty or r.width < 40 or r.height < 40:
        # safe upper-band fallback
        r = fitz.Rect(pr.x0 + 24, pr.y0 + 36, pr.x1 - 24, pr.y0 + pr.height * 0.5)
        r.intersect(pr)
    # ensure integer-ish positive size
    if r.x1 <= r.x0 + 10:
        r.x1 = min(pr.x1 - 8, r.x0 + 200)
    if r.y1 <= r.y0 + 10:
        r.y1 = min(pr.y1 - 8, r.y0 + 160)
    return r


def render_clip(page: fitz.Page, clip: fitz.Rect, out: Path) -> None:
    clip = normalize_clip(page, clip)
    zoom = DPI / 72.0
    mat = fitz.Matrix(zoom, zoom)
    try:
        pix = page.get_pixmap(matrix=mat, clip=clip, alpha=False)
    except Exception:
        pr = page.rect
        clip = fitz.Rect(pr.x0 + 24, pr.y0 + 40, pr.x1 - 24, min(pr.y1 - 40, pr.y0 + 360))
        pix = page.get_pixmap(matrix=mat, clip=clip, alpha=False)
    if pix.width < 200 or pix.height < 120:
        pr = page.rect
        clip = fitz.Rect(pr.x0 + 20, pr.y0 + 30, pr.x1 - 20, pr.y0 + pr.height * 0.55)
        pix = page.get_pixmap(matrix=mat, clip=normalize_clip(page, clip), alpha=False)
    out.parent.mkdir(parents=True, exist_ok=True)
    pix.save(str(out))


def process(p: Paper) -> dict | None:
    try:
        doc = fitz.open(p.pdf)
    except Exception as e:
        return {"title": p.title, "error": str(e)}

    candidates: list[tuple[float, int, str, fitz.Rect]] = []
    n = min(len(doc), MAX_SCAN)
    for i in range(n):
        hit = pick_best_on_page(doc[i], i)
        if hit:
            sc, text, crop = hit
            candidates.append((sc, i, text, crop))

    # No loose fallback — prefer miss over wrong figure
    if not candidates:
        doc.close()
        return {
            "title": p.title,
            "venue": p.venue,
            "key": p.key,
            "error": "no_framework_caption",
        }

    candidates.sort(key=lambda x: x[0], reverse=True)
    sc, i, text, crop = candidates[0]

    if sc < 4.0 and "fallback" not in text:
        doc.close()
        return {
            "title": p.title,
            "venue": p.venue,
            "key": p.key,
            "error": f"low_score:{sc:.1f}:{text[:80]}",
        }
    if NEG.search(text) and not POS.search(text):
        doc.close()
        return {
            "title": p.title,
            "venue": p.venue,
            "key": p.key,
            "error": f"neg_caption:{text[:80]}",
        }

    venue_tag = "top" if VENUE_HINT_RE.search(p.venue) or VENUE_HINT_RE.search(p.title) else "other"
    fname = f"{venue_tag}__{slug(p.title)}__p{i+1:02d}.png"
    out_path = OUT / fname
    render_clip(doc[i], crop, out_path)
    doc.close()

    return {
        "title": p.title,
        "venue": p.venue,
        "key": p.key,
        "venue_tag": venue_tag,
        "page": i + 1,
        "score": round(sc, 2),
        "caption": text,
        "file": fname,
        "dpi": DPI,
        "crop": [round(crop.x0, 1), round(crop.y0, 1), round(crop.x1, 1), round(crop.y1, 1)],
        "bytes": out_path.stat().st_size,
    }


def main():
    if OUT.exists():
        for f in OUT.glob("*.png"):
            f.unlink()
    OUT.mkdir(parents=True, exist_ok=True)

    papers = load_papers()
    papers.sort(
        key=lambda p: (
            0 if VENUE_HINT_RE.search(p.venue or "") or VENUE_HINT_RE.search(p.title) else 1,
            p.title.lower(),
        )
    )
    print(f"papers={len(papers)} → {OUT}")

    ok, fail = [], []
    best_by_slug: dict[str, dict] = {}
    for idx, p in enumerate(papers, 1):
        print(f"[{idx}/{len(papers)}] {p.title[:64]}")
        rec = process(p)
        if rec is None:
            continue
        if rec.get("error") or not rec.get("file"):
            fail.append(rec)
            print(f"   FAIL {rec.get('error')}")
            continue
        s = slug(p.title)
        prev = best_by_slug.get(s)
        if prev and prev.get("score", 0) >= rec.get("score", 0):
            # drop duplicate lower-score file
            dup = OUT / rec["file"]
            if dup.exists() and dup.name != prev["file"]:
                dup.unlink(missing_ok=True)
            print(f"   SKIP dup keep {prev['file'][:40]}")
            continue
        if prev:
            old = OUT / prev["file"]
            if old.exists() and old.name != rec["file"]:
                old.unlink(missing_ok=True)
        best_by_slug[s] = rec
        print(f"   OK p{rec['page']} sc={rec['score']} {rec['file'][:50]}")
    ok = list(best_by_slug.values())

    manifest = {"count": len(ok), "failed": len(fail), "items": ok, "failures": fail}
    (OUT / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    lines = [
        "# Framework-only crops（每篇 1 张 · 仅 pipeline 区域）",
        "",
        f"DPI={DPI} · 成功 {len(ok)} · 失败/跳过 {len(fail)}",
        "",
        "| File | Title | Venue | Page | Score | Caption |",
        "|------|-------|-------|------|-------|---------|",
    ]
    for r in ok:
        cap = (r.get("caption") or "").replace("|", "/").replace("\n", " ")[:80]
        lines.append(
            f"| `{r['file']}` | {r['title'][:50].replace('|','/')} | "
            f"{(r.get('venue') or '')[:28].replace('|','/')} | {r['page']} | "
            f"{r['score']} | {cap} |"
        )
    if fail:
        lines += ["", "## Failures", ""]
        for r in fail:
            lines.append(f"- {r.get('title','?')[:60]}: `{r.get('error')}`")
    (OUT / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("DONE ok=", len(ok), "fail=", len(fail))


if __name__ == "__main__":
    main()
