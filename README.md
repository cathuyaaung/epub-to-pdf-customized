# epub-to-pdf-customized

Convert an EPUB ebook into a print-ready PDF, formatted for US Letter paper,
with a running header (book title) and page numbers — tuned by hand-editing
one CSS file rather than fighting a GUI.

## How it works

1. **`src/extract.py`** unpacks the EPUB's chapters (in reading order) into
   one combined HTML file, and pulls out images/fonts so they can be
   referenced from CSS.
2. **`src/build.py`** wraps that HTML with a print stylesheet
   (`styles/print.css`) and renders it to PDF with
   [WeasyPrint](https://weasyprint.org/), which supports CSS Paged Media —
   so the page size, margins, running header and footer page numbers are
   all just CSS.
3. **`src/extract_page.py`** pulls a single page (or page range) out of a
   rendered PDF — handy for pulling one test page to check the layout
   before rendering the whole book.

## Setup

```bash
pip install -r requirements.txt
```

`pdf2image` (used only if you want to preview pages as images) needs
[poppler](https://poppler.freedesktop.org/) installed separately:
- macOS: `brew install poppler`
- Ubuntu/Debian: `apt install poppler-utils`
- Windows: install poppler and add its `bin/` folder to PATH, or skip
  previews and just open the PDF directly.

## Usage

```bash
# 1. Extract the book's content
python3 src/extract.py --epub input/book.epub --workdir work/

# 2. Quick test render — first 8 chapter-parts only, to check styling
python3 src/build.py --workdir work/ --css styles/print.css --out work/test.pdf --parts 8

# 3. Pull a single page out of that test render to look at
python3 src/extract_page.py --in work/test.pdf --page 8 --out work/test_page.pdf

# 4. Once the styling looks right, render the whole book
python3 src/build.py --workdir work/ --css styles/print.css --out book.pdf
```

Put your source `.epub` in `input/` (gitignored — books aren't committed
here, just the tool).

## Customizing the layout

Everything about the page is in `styles/print.css`:

| What | Where |
|---|---|
| Page size / margins | the `@page { size: letter; margin: ...; }` rule |
| Header text (book title) | `@top-center { content: "..."; }` — `build.py` fills this in automatically from the EPUB's metadata, or pass `--title "Custom Title"` to override |
| Page numbers | `@bottom-center { content: counter(page); }` |
| No header/footer on the first page | the `@page :first { ... }` rule |
| Body font / size / line spacing | the `body { ... }` rule |
| Chapter heading style | the `h1` / `.element-number` rules |
| Where page breaks happen | `.element-number-block`, `#full-page-image`, etc. |

After editing the CSS, just re-run step 2/4 above — no need to re-extract
unless the source EPUB changed.

## Notes

- Generated PDFs, the extracted `work/` directory, and any `.epub` files
  are gitignored on purpose — this repo holds the *tool*, not any
  particular book, which may be under copyright.
- The extraction keeps each EPUB spine item as a `<div class="chapter-part">`
  so CSS can target page breaks (e.g. starting every chapter on a fresh
  page) without needing to touch the Python.
