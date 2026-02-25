#!/usr/bin/env python3
"""Convert HTML race-results tables to semicolon-separated CSV files."""

import argparse
import csv
import os
import sys
from html.parser import HTMLParser
from pathlib import Path


class TableParser(HTMLParser):
    """Parse an HTML file and extract rows from the first <table class="points">."""

    def __init__(self):
        super().__init__()
        self.in_table = False
        self.in_row = False
        self.in_cell = False
        self.is_header = False
        self.headers = []
        self.rows = []
        self._current_row = []
        self._current_cell = ""

    def handle_starttag(self, tag, attrs):
        attrs_dict = dict(attrs)
        if tag == "table" and "points" in attrs_dict.get("class", ""):
            self.in_table = True
        elif self.in_table and tag == "tr":
            self.in_row = True
            self._current_row = []
            self.is_header = "header" in attrs_dict.get("class", "")
        elif self.in_row and tag in ("th", "td"):
            self.in_cell = True
            self._current_cell = ""

    def handle_endtag(self, tag):
        if self.in_cell and tag in ("th", "td"):
            self.in_cell = False
            self._current_row.append(self._current_cell.strip())
        elif self.in_row and tag == "tr":
            self.in_row = False
            if self.is_header:
                self.headers = self._current_row
            else:
                self.rows.append(self._current_row)
        elif self.in_table and tag == "table":
            self.in_table = False

    def handle_data(self, data):
        if self.in_cell:
            self._current_cell += data


def convert_file(html_path: Path, export_dir: Path) -> Path:
    """Convert a single HTML file to CSV. Returns the output path."""
    parser = TableParser()
    parser.feed(html_path.read_text(encoding="utf-8"))

    if not parser.headers:
        print(f"Warning: no table found in {html_path}", file=sys.stderr)
        return None

    # Skip first 2 data rows (status messages)
    data_rows = parser.rows[2:]

    # Output filename: remove spaces, change extension
    out_name = html_path.stem.replace(" ", "") + ".csv"
    export_dir.mkdir(parents=True, exist_ok=True)
    out_path = export_dir / out_name

    with open(out_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, delimiter=";")
        writer.writerow(parser.headers)
        writer.writerows(data_rows)

    print(f"Wrote {out_path}  ({len(data_rows)} rows)")
    return out_path


def main():
    ap = argparse.ArgumentParser(description="Convert HTML race-results tables to CSV.")
    group = ap.add_mutually_exclusive_group(required=True)
    group.add_argument("--file", type=Path, help="Single HTML file to convert")
    group.add_argument("--dir", type=Path, help="Directory of HTML files to convert")
    args = ap.parse_args()

    script_dir = Path(__file__).resolve().parent
    export_dir = script_dir / "exports"

    if args.file:
        if not args.file.exists():
            ap.error(f"File not found: {args.file}")
        convert_file(args.file, export_dir)
    else:
        if not args.dir.is_dir():
            ap.error(f"Directory not found: {args.dir}")
        html_files = sorted(args.dir.glob("*.html"))
        if not html_files:
            print(f"No .html files found in {args.dir}", file=sys.stderr)
            sys.exit(1)
        for f in html_files:
            convert_file(f, export_dir)


if __name__ == "__main__":
    main()
