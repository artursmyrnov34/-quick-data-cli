import csv
import json
import argparse
import sys
from pathlib import Path


def csv_to_json(input_path: Path, output_path: Path, indent: int = 2) -> None:
    with input_path.open(mode="r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    with output_path.open(mode="w", encoding="utf-8") as f:
        json.dump(rows, f, indent=indent, ensure_ascii=False)
    print(f"Converted {len(rows)} rows -> {output_path}")


def json_to_csv(input_path: Path, output_path: Path) -> None:
    with input_path.open(mode="r", encoding="utf-8") as f:
        data = json.load(f)

    if not isinstance(data, list) or not data:
        raise ValueError("JSON input must be a non-empty list of objects.")

    headers = list(data[0].keys())
    with output_path.open(mode="w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(data)
    print(f"Converted {len(data)} records -> {output_path}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Lightweight CLI tool to convert between CSV and JSON files."
    )
    parser.add_argument("input", type=Path, help="Path to input file (.csv or .json)")
    parser.add_argument("-o", "--output", type=Path, help="Path to output file")
    parser.add_argument("--indent", type=int, default=2, help="JSON indentation level")

    args = parser.parse_args()
    input_path: Path = args.input

    if not input_path.exists():
        print(f"Error: File '{input_path}' not found.", file=sys.stderr)
        sys.exit(1)

    suffix = input_path.suffix.lower()
    if suffix == ".csv":
        output_path = args.output or input_path.with_suffix(".json")
        csv_to_json(input_path, output_path, args.indent)
    elif suffix == ".json":
        output_path = args.output or input_path.with_suffix(".csv")
        json_to_csv(input_path, output_path)
    else:
        print("Error: Unsupported format. Use .csv or .json.", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
