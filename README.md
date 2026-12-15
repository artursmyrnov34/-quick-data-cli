# # quick-data-cli

A zero-dependency Python command-line utility for fast conversion, filtering, and validation between CSV and JSON files.

## Features
- Convert `.csv` to `.json` and `.json` to `.csv` with full UTF-8/BOM support
- Custom CSV delimiter support (`--delimiter`, e.g., `;` or `\t`)
- Column selection and filtering (`--columns`)
- Row limiting for quick sampling (`--limit`)
- Structure validation mode without writing files (`--validate`)
- Zero third-party dependencies (Python 3.8+ standard library)

## Usage

Convert CSV to JSON:
```bash
python converter.py data.csv
