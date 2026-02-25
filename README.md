# MyLaps Result Converter

Converts MyLaps HTML race-results tables to semicolon-separated CSV files.

## Usage

```bash
# Convert a single file
python convert.py --file "ACC DTS  - Dames - Heren 45+.html"

# Convert all .html files in a directory
python convert.py --dir ./some_folder
```

## Output

CSV files are written to an `exports/` directory next to the script. Spaces are removed from the filename and the extension is changed to `.csv`.

```
ACC DTS  - Dames - Heren 45+.html  →  exports/ACCDTS-Dames-Heren45+.csv
```

The first two data rows in the HTML table (status messages "Tijdwaarneming gestart" and "Start categorie") are automatically skipped. The output uses `;` as delimiter.

## Requirements

Python 3 — no external dependencies (uses stdlib `html.parser` and `csv`).
