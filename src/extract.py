"""
extract.py — Unpack an EPUB's spine (reading order) into one combined HTML
body, with images pulled out to disk and image paths rewritten to match.

Usage:
    python3 extract.py --epub path/to/book.epub --workdir work/

Produces, inside --workdir:
    combined_body.html   - every spine item's <body> content, in order,
                            each wrapped in <div class="chapter-part">
    meta.txt             - book title (line 1), author (line 2)
    images/              - every image used in the book
    fonts/               - every embedded font (.ttf/.otf) in the book
"""
import argparse
import os
import re

import ebooklib
from ebooklib import epub
from bs4 import BeautifulSoup


def extract(epub_path: str, workdir: str, skip_titlepage: bool = True):
    os.makedirs(workdir, exist_ok=True)
    os.makedirs(os.path.join(workdir, "images"), exist_ok=True)
    os.makedirs(os.path.join(workdir, "fonts"), exist_ok=True)

    book = epub.read_epub(epub_path)

    title_meta = book.get_metadata("DC", "title")
    author_meta = book.get_metadata("DC", "creator")
    title = title_meta[0][0] if title_meta else "Untitled"
    author = author_meta[0][0] if author_meta else ""

    spine_ids = [s[0] for s in book.spine]

    # Pull every image to workdir/images, remembering basename -> new path
    image_map = {}
    for item in book.get_items():
        if item.get_type() == ebooklib.ITEM_IMAGE:
            basename = os.path.basename(item.get_name())
            out_path = os.path.join(workdir, "images", basename)
            with open(out_path, "wb") as f:
                f.write(item.get_content())
            image_map[basename] = "images/" + basename

    # Pull every embedded font too, so @font-face rules can find them
    for item in book.get_items():
        name = item.get_name()
        if name.lower().endswith((".ttf", ".otf")):
            basename = os.path.basename(name)
            out_path = os.path.join(workdir, "fonts", basename)
            with open(out_path, "wb") as f:
                f.write(item.get_content())

    body_parts = []
    for sid in spine_ids:
        item = book.get_item_with_id(sid)
        if item is None:
            continue
        name = item.get_name()
        if skip_titlepage and "titlepage" in name:
            continue
        soup = BeautifulSoup(item.get_content(), "html.parser")
        body = soup.find("body")
        if body is None:
            continue
        for img in body.find_all("img"):
            base = os.path.basename(img.get("src", ""))
            if base in image_map:
                img["src"] = image_map[base]
        for img in body.find_all("image"):  # inline SVG <image>
            href = img.get("xlink:href") or img.get("href")
            if href and os.path.basename(href) in image_map:
                img["xlink:href"] = image_map[os.path.basename(href)]
        body_parts.append(str(body))

    combined = ""
    for bp in body_parts:
        inner = re.sub(r"^<body[^>]*>", "", bp)
        inner = re.sub(r"</body>$", "", inner)
        combined += f'<div class="chapter-part">{inner}</div>\n'

    with open(os.path.join(workdir, "combined_body.html"), "w", encoding="utf-8") as f:
        f.write(combined)

    with open(os.path.join(workdir, "meta.txt"), "w", encoding="utf-8") as f:
        f.write(f"{title}\n{author}\n")

    return title, author, len(body_parts)


def main():
    ap = argparse.ArgumentParser(description="Extract an EPUB's content into a combined HTML body.")
    ap.add_argument("--epub", required=True, help="Path to the source .epub file")
    ap.add_argument("--workdir", required=True, help="Directory to write extracted content into")
    args = ap.parse_args()

    title, author, n_parts = extract(args.epub, args.workdir)
    print(f"Title: {title}")
    print(f"Author: {author}")
    print(f"Extracted {n_parts} body sections into {args.workdir}")


if __name__ == "__main__":
    main()
