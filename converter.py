import argparse
import csv
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

__version__ = "1.1.0"


def filter_columns(
    rows: List[Dict[str, Any]], columns: Optional[List[str]]
) -> List[Dict[str, Any]]:
    if not columns:
        return rows
    return [{col: row.get(col, "") for col in columns} for row in rows]


def csv_to_json(
    input_path: Path,
    output_path: Optional[Path],
    delimiter: str = ",",
    columns: Optional[List[str]] = None,
    limit: Optional[int] = None,
    indent: int = 2,
    validate_only: bool = False,
) -> int:
    with input_path.open(mode="r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f, delimiter=delimiter)
        if not reader.fieldnames:
            raise ValueError("CSV file has no headers or is empty.")
        rows: List[Dict[str, Any]] = list(reader)

    if limit is not None and limit >= 0:
        rows = rows[:limit]

    rows = filter_columns(rows, columns)

    if validate_only:
        print(f"Valid CSV: {len(rows)} rows, {len(reader.fieldnames)} columns.")
        return len(rows)

    target = output_path or input_path.with_suffix(".json")
    with target.open(mode="w", encoding="utf-8") as f:
        json.dump(rows, f, indent=indent, ensure_ascii=False)
    print(f"Converted {len(rows)} rows -> {target}")
    return len(rows)


def json_to_csv(
    input_path: Path,
    output_path: Optional[Path],
    delimiter: str = ",",
    columns: Optional[List[str]] = None,
    limit: Optional[int] = None,
    validate_only: bool = False,
) -> int:
    with input_path.open(mode="r", encoding="utf-8") as f:
        data = json.load(f)

    if not isinstance(data, list) or not data:
        raise ValueError("JSON input must be a non-empty list of objects.")

    if not all(isinstance(item, dict) for item in data):
        raise ValueError("All items in the JSON array must be objects.")

    if limit is not None and limit >= 0:
        data = data[:limit]

    data = filter_columns(data, columns)
    headers = columns if columns else list(data[0].keys())

    if validate_only:
        print(f"Valid JSON: {len(data)} records, {len(headers)} fields.")
        return len(data)

    target = output_path or input_path.with_suffix(".csv")
    with target.open(mode="w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=headers, delimiter=delimiter)
        writer.writeheader()
        writer.writerows(data)
    print(f"Converted {len(data)} records -> {target}")
    return len(data)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Lightweight CLI tool to convert and validate CSV/JSON files."
    )
    parser.add_argument("input", type=Path, help="Path to input file (.csv or .json)")
    parser.add_argument("-o", "--output", type=Path, help="Path to output file")
    parser.add_argument(
        "-d",
        "--delimiter",
        type=str,
        default=",",
        help="CSV delimiter character (default: ',')",
    )
    parser.add_argument(
        "-c",
        "--columns",
        type=str,
        help="Comma-separated list of columns to keep (e.g. 'id,name,email')",
    )
    parser.add_argument(
        "-l", "--limit", type=int, help="Limit conversion to the first N rows"
    )
    parser.add_argument(
        "--indent", type=int, default=2, help="JSON indentation level (default: 2)"
    )
    parser.add_argument(
        "--validate",
        action="store_true",
        help="Validate structure without writing an output file",
    )
    parser.add_argument(
        "-v", "--version", action="version", version=f"%(prog)s {__version__}"
    )

    args = parser.parse_args()
    input_path: Path = args.input

    if not input_path.exists():
        print(f"Error: File '{input_path}' not found.", file=sys.stderr)
        sys.exit(1)

    columns = (
        [c.strip() for c in args.columns.split(",") if c.strip()]
        if args.columns
        else None
    )

    try:
        suffix = input_path.suffix.lower()
        if suffix == ".csv":
            csv_to_json(
                input_path=input_path,
                output_path=args.output,
                delimiter=args.delimiter,
                columns=columns,
                limit=args.limit,
                indent=args.indent,
                validate_only=args.validate,
            )
        elif suffix == ".json":
            json_to_csv(
                input_path=input_path,
                output_path=args.output,
                delimiter=args.delimiter,
                columns=columns,
                limit=args.limit,
                validate_only=args.validate,
            )
        else:
            print("Error: Unsupported format. Use .csv or .json.", file=sys.stderr)
            sys.exit(1)
    except (ValueError, json.JSONDecodeError, csv.Error) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
