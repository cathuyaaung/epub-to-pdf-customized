"""
extract_page.py — Pull a single page (or page range) out of a PDF.
Handy for grabbing one test page to review before committing to a full
render of a long book.

Usage:
    python3 extract_page.py --in test.pdf --page 8 --out test_page8.pdf
    python3 extract_page.py --in test.pdf --start 8 --end 10 --out pages8-10.pdf
"""
import argparse

from pypdf import PdfReader, PdfWriter


def main():
    ap = argparse.ArgumentParser(description="Extract page(s) from a PDF (1-indexed).")
    ap.add_argument("--in", dest="in_path", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--page", type=int, help="Single page number (1-indexed)")
    ap.add_argument("--start", type=int, help="Start page (1-indexed, inclusive)")
    ap.add_argument("--end", type=int, help="End page (1-indexed, inclusive)")
    args = ap.parse_args()

    reader = PdfReader(args.in_path)
    writer = PdfWriter()

    if args.page is not None:
        writer.add_page(reader.pages[args.page - 1])
    elif args.start is not None and args.end is not None:
        for i in range(args.start - 1, args.end):
            writer.add_page(reader.pages[i])
    else:
        raise SystemExit("Specify either --page, or both --start and --end")

    with open(args.out, "wb") as f:
        writer.write(f)
    print("Wrote", args.out)


if __name__ == "__main__":
    main()
