#!/usr/bin/env python3
"""Extract high-res framework / overview figures from local Zotero PDFs.

Strategy per PDF:
1. Prefer pages whose text mentions Fig/Figure + framework/overview/pipeline/…
2. Also score early pages (1–6) by figure-likeness of large images / page layout.
3. Render selected pages at 250 DPI; if a large image XObject exists, also export it.
4. Write catalog.jsonl + index.md under the output folder.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sqlite3
import unicodedata
from dataclasses import dataclass, asdict
from pathlib import Path

import fitz  # PyMuPDF

# Maintainer-only helper. Defaults via env; never hardcode personal paths.
ZOTERO_DB = Path(os.environ.get("ZOTERO_DB", Path.home() / "Zotero" / "zotero.sqlite"))
STORAGE = Path(os.environ.get("ZOTERO_STORAGE", Path.home() / "Zotero" / "storage"))
OUT = Path(os.environ.get("ZOTERO_FIG_OUT", "references/zotero_framework_figs"))
DPI = 250
MAX_PAGES_SCAN = 12
MAX_FIGS_PER_PAPER = 3

VENUE_HINT_RE = re.compile(
    r"CVPR|ICCV|ECCV|NeurIPS|NIPS|ICLR|ICML|AAAI|ACM\s*MM|Multimedia|"
    r"ICLR|WACV|BMVC|TPAMI|TIFS|Nature|ICLR|Findings|Workshop",
    re.I,
)

FIG_HINT = re.compile(
    r"(fig\.?\s*\d|figure\s*\d|framework|overview|pipeline|architecture|"
    r"overall\s+structure|method\s+overview|our\s+approach|"
    r"system\s+overview|training\s+pipeline|模型|框架|流程|总览)",
    re.I,
)

SKIP_TITLE = re.compile(
    r"survey|introduction to|blueprint|cross-cultural|写作|综述(?!.*检测)",
    re.I,
)


def slug(s: str, n: int = 60) -> str:
    s = unicodedata.normalize("NFKD", s)
    s = re.sub(r"[^\w\u4e00-\u9fff\-]+", "_", s, flags=re.U).strip("_")
    return (s[:n] or "paper").strip("_")


@dataclass
class Paper:
    item_id: int | None
    key: str
    title: str
    venue: str
    pdf: Path


def load_papers() -> list[Paper]:
    """Map storage KEY → best parent metadata; keep unique PDF files."""
    conn = sqlite3.connect(f"file:{ZOTERO_DB}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    # attachment key + parent title/venue
    rows = conn.execute(
        """
        SELECT
          att.key AS att_key,
          parent.itemID AS parent_id,
          (SELECT v.value FROM itemData d
             JOIN itemDataValues v ON d.valueID=v.valueID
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
    seen_hash: set[str] = set()

    for folder in sorted(STORAGE.iterdir()):
        if not folder.is_dir():
            continue
        pdfs = list(folder.glob("*.pdf"))
        if not pdfs:
            continue
        # prefer largest pdf in folder (main paper vs tiny stub)
        pdf = max(pdfs, key=lambda p: p.stat().st_size)
        if pdf.stat().st_size < 80_000:
            continue
        h = hashlib.md5(pdf.read_bytes()[:200_000]).hexdigest()
        if h in seen_hash:
            continue
        seen_hash.add(h)

        meta = by_key.get(folder.name)
        title = (meta["title"] if meta and meta["title"] else pdf.stem)
        venue = (meta["venue"] if meta and meta["venue"] else "")
        parent_id = meta["parent_id"] if meta else None
        if SKIP_TITLE.search(title or ""):
            continue
        papers.append(
            Paper(
                item_id=parent_id,
                key=folder.name,
                title=title.strip(),
                venue=(venue or "").strip(),
                pdf=pdf,
            )
        )
    return papers


def page_score(doc: fitz.Document, i: int) -> tuple[float, str]:
    page = doc[i]
    text = page.get_text("text") or ""
    reason = []
    score = 0.0
    if FIG_HINT.search(text):
        score += 5.0
        reason.append("fig_hint")
    # early page bonus
    if i < 3:
        score += 1.5
    elif i < 6:
        score += 0.5
    # large drawings / images
    imgs = page.get_images(full=True)
    for img in imgs:
        try:
            xref = img[0]
            w, h = img[2], img[3]
            if w * h > 180_000:
                score += 2.0
                reason.append(f"img_{w}x{h}")
        except Exception:
            pass
    # drawings density (vector figures)
    try:
        paths = page.get_drawings()
        if len(paths) > 40:
            score += 2.0
            reason.append(f"drawings_{len(paths)}")
        elif len(paths) > 15:
            score += 1.0
            reason.append(f"drawings_{len(paths)}")
    except Exception:
        pass
    # caption line
    if re.search(r"Fig(?:ure)?\.?\s*[1I]\b", text, re.I):
        score += 3.0
        reason.append("fig1")
    return score, ",".join(reason) or "low"


def render_page(page: fitz.Page, out_path: Path) -> None:
    zoom = DPI / 72.0
    mat = fitz.Matrix(zoom, zoom)
    pix = page.get_pixmap(matrix=mat, alpha=False)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    pix.save(str(out_path))


def export_large_images(doc: fitz.Document, page_index: int, out_dir: Path, stem: str) -> list[Path]:
    """Export large image XObjects from a page (often the figure raster)."""
    saved: list[Path] = []
    page = doc[page_index]
    for n, img in enumerate(page.get_images(full=True)):
        xref = img[0]
        try:
            w, h = img[2], img[3]
        except Exception:
            w = h = 0
        if w * h < 220_000:
            continue
        try:
            info = doc.extract_image(xref)
        except Exception:
            continue
        ext = info.get("ext", "png")
        if ext.lower() in ("jpg", "jpeg"):
            ext = "jpg"
        else:
            ext = "png"
            # re-encode via pixmap for clarity if needed
        path = out_dir / f"{stem}_img{n}.{ext}"
        path.write_bytes(info["image"])
        # skip tiny bytes
        if path.stat().st_size < 20_000:
            path.unlink(missing_ok=True)
            continue
        saved.append(path)
    return saved


def process_paper(p: Paper, out_root: Path) -> dict:
    venue_tag = "top" if VENUE_HINT_RE.search(p.venue) or VENUE_HINT_RE.search(p.title) else "other"
    folder = out_root / f"{venue_tag}_{slug(p.title)}"
    folder.mkdir(parents=True, exist_ok=True)

    record = {
        "key": p.key,
        "item_id": p.item_id,
        "title": p.title,
        "venue": p.venue,
        "pdf": str(p.pdf),
        "venue_tag": venue_tag,
        "figures": [],
        "error": None,
    }
    try:
        doc = fitz.open(p.pdf)
    except Exception as e:
        record["error"] = f"open: {e}"
        return record

    scored: list[tuple[float, int, str]] = []
    n = min(len(doc), MAX_PAGES_SCAN)
    for i in range(n):
        sc, why = page_score(doc, i)
        if sc >= 3.0:
            scored.append((sc, i, why))
    scored.sort(reverse=True)
    # always consider page 0–2 if nothing scored well
    if not scored:
        for i in range(min(3, len(doc))):
            sc, why = page_score(doc, i)
            scored.append((sc, i, why))
        scored.sort(reverse=True)

    picked = []
    seen_pages = set()
    for sc, i, why in scored:
        if i in seen_pages:
            continue
        seen_pages.add(i)
        picked.append((sc, i, why))
        if len(picked) >= MAX_FIGS_PER_PAPER:
            break

    for rank, (sc, i, why) in enumerate(picked, 1):
        stem = f"p{i+1:02d}_rank{rank}"
        page_png = folder / f"{stem}_page.png"
        render_page(doc[i], page_png)
        figs = [{
            "file": page_png.name,
            "type": "page_render",
            "page": i + 1,
            "score": sc,
            "reason": why,
            "dpi": DPI,
        }]
        # also dump large embedded images
        for img_path in export_large_images(doc, i, folder, stem):
            figs.append({
                "file": img_path.name,
                "type": "embedded_image",
                "page": i + 1,
                "score": sc,
                "reason": why + ",embedded",
                "dpi": None,
            })
        record["figures"].extend(figs)

    # meta
    (folder / "meta.json").write_text(
        json.dumps({**record, "folder": folder.name}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    doc.close()
    return record


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    papers = load_papers()
    # Prefer top-venue first, then rest; cap if huge
    papers.sort(key=lambda p: (0 if VENUE_HINT_RE.search(p.venue or "") or VENUE_HINT_RE.search(p.title) else 1, p.title.lower()))
    print(f"papers with PDFs: {len(papers)}")

    catalog = []
    for idx, p in enumerate(papers, 1):
        print(f"[{idx}/{len(papers)}] {p.title[:70]}…")
        rec = process_paper(p, OUT)
        catalog.append(rec)
        print(f"   figs={len(rec['figures'])} err={rec['error']}")

    (OUT / "catalog.json").write_text(
        json.dumps(catalog, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    # index.md
    lines = [
        "# Zotero 顶会 / 论文框架图截取",
        "",
        f"来源：本地 Zotero (`~/Zotero`) · 渲染 DPI={DPI} · 共 {len(catalog)} 篇",
        "",
        "| # | Venue tag | Title | Venue | Figures |",
        "|---|-----------|-------|-------|---------|",
    ]
    for i, r in enumerate(catalog, 1):
        figs = ", ".join(f["file"] for f in r["figures"][:4]) or (r["error"] or "—")
        title = r["title"].replace("|", "/")
        venue = (r["venue"] or "").replace("|", "/")[:40]
        folder = slug(r["title"])
        # find actual folder
        tag = r["venue_tag"]
        link = f"{tag}_{slug(r['title'])}"
        lines.append(
            f"| {i} | {tag} | [{title[:55]}]({link}/) | {venue} | {len(r['figures'])}: {figs[:80]} |"
        )
    (OUT / "index.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("DONE", OUT)


if __name__ == "__main__":
    main()
