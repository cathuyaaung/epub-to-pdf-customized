"""
build.py — Render the combined HTML body (from extract.py) to a paginated
PDF using WeasyPrint, with a CSS file that controls page size, margins,
running header (book title) and footer (page number).

Usage:
    # Render the whole book
    python3 build.py --workdir work/ --css ../styles/print.css --out book.pdf

    # Render only the first N <div class="chapter-part"> sections
    # (handy for a quick test render while you're tuning the CSS)
    python3 build.py --workdir work/ --css ../styles/print.css --out test.pdf --parts 8
"""
import argparse
import os
import re

from weasyprint import HTML


def load_meta(workdir: str):
    with open(os.path.join(workdir, "meta.txt"), encoding="utf-8") as f:
        lines = f.read().splitlines()
    title = lines[0] if len(lines) > 0 else "Book"
    author = lines[1] if len(lines) > 1 else ""
    return title, author


def load_css(css_path: str, title: str) -> str:
    with open(css_path, encoding="utf-8") as f:
        css = f.read()
    safe_title = title.replace('"', '\\"')
    return css.replace("BOOK_TITLE_PLACEHOLDER", safe_title)


def wrap_html(body_inner: str, title: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{title}</title>
</head>
<body>
{body_inner}
</body>
</html>"""


def build(workdir: str, css_path: str, out_path: str, n_parts: int = None,
          title_override: str = None):
    title, author = load_meta(workdir)
    if title_override:
        title = title_override

    with open(os.path.join(workdir, "combined_body.html"), encoding="utf-8") as f:
        body = f.read()

    if n_parts is not None:
        parts = re.findall(
            r'<div class="chapter-part">.*?</div>\s*(?=<div class="chapter-part">|\Z)',
            body, re.DOTALL,
        )
        body = "".join(parts[:n_parts])

    html_doc = wrap_html(body, title)
    css = load_css(css_path, title)

    tmp_html = os.path.join(workdir, "_render.html")
    tmp_css = os.path.join(workdir, "_print.css")
    with open(tmp_html, "w", encoding="utf-8") as f:
        f.write(html_doc)
    with open(tmp_css, "w", encoding="utf-8") as f:
        f.write(css)

    HTML(tmp_html, base_url=workdir + os.sep).write_pdf(out_path, stylesheets=[tmp_css])
    return out_path


def main():
    ap = argparse.ArgumentParser(description="Render the extracted book body to a PDF.")
    ap.add_argument("--workdir", required=True, help="Directory produced by extract.py")
    ap.add_argument("--css", required=True, help="Print stylesheet to use")
    ap.add_argument("--out", required=True, help="Output PDF path")
    ap.add_argument("--parts", type=int, default=None,
                     help="Only render the first N chapter-parts (for quick test renders)")
    ap.add_argument("--title", default=None, help="Override the book title used in the header")
    args = ap.parse_args()

    out = build(args.workdir, args.css, args.out, n_parts=args.parts, title_override=args.title)
    print("Wrote", out)


if __name__ == "__main__":
    main()
