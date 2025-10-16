"""
CSV NaN Cleaner

Replaces NaN values in benchmark result CSV files with a specified integer.

Usage (Windows PowerShell):
  python -m src.tools.clean_csv_nans --input results --value 0 --inplace
  python -m src.tools.clean_csv_nans --input results --output results\cleaned --value 0

Options:
  --input/-i   Input directory containing CSV files (default: results)
  --output/-o  Output directory; if omitted with --inplace, edits source files
  --pattern/-p Glob pattern for CSV files (default: *.csv)
  --value/-v   Integer value to fill NaNs with (default: 0)
  --inplace    Modify files in place (mutually exclusive with --output)
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Optional

import pandas as pd


def clean_csv_file(src: Path, dst: Path, fill_value: int) -> dict:
    df = pd.read_csv(src)

    # Count NaNs before
    total_cells = df.size
    nan_before = int(df.isna().sum().sum())

    # Fill NaNs globally with the specified integer value
    df = df.fillna(fill_value)

    # Attempt to cast obviously-integer numeric columns to integer dtype
    # Only cast columns that are numeric and have no fractional component after fill
    for col in df.select_dtypes(include=["float", "float64", "float32", "int", "int64", "Int64"]).columns:
        series = df[col]
        # If all non-null values are integer-like, cast to pandas nullable Int64
        try:
            # Check if fractional component is ~0 for all values
            is_int_like = (series.dropna() == series.dropna().astype(int))
            if is_int_like.all():
                df[col] = series.astype("Int64")
        except Exception:
            # Keep original type if casting check fails
            pass

    dst.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(dst, index=False)

    nan_after = int(pd.read_csv(dst).isna().sum().sum())
    return {
        "file": str(src),
        "output": str(dst),
        "nan_before": nan_before,
        "nan_after": nan_after,
        "replaced": nan_before - nan_after,
    }


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Replace NaN with an integer in CSV files")
    parser.add_argument("--input", "-i", default="results", help="Input directory containing CSV files")
    parser.add_argument("--output", "-o", default=None, help="Output directory (omit with --inplace to edit in place)")
    parser.add_argument("--pattern", "-p", default="*.csv", help="Glob pattern to match CSV files")
    parser.add_argument("--value", "-v", type=int, default=0, help="Integer value to fill NaNs with")
    parser.add_argument("--inplace", action="store_true", help="Modify files in place")

    args = parser.parse_args(argv)

    input_dir = Path(args.input)
    if not input_dir.exists():
        print(f"Error: input directory not found: {input_dir}")
        return 1

    if args.output and args.inplace:
        print("Error: --output and --inplace are mutually exclusive")
        return 1

    output_dir = Path(args.output) if args.output else input_dir

    csv_files = sorted(input_dir.glob(args.pattern))
    if not csv_files:
        print(f"No CSV files found in {input_dir} matching pattern '{args.pattern}'")
        return 0

    print("\n=== CSV NaN Cleaner ===")
    print(f"Input:   {input_dir.resolve()}")
    print(f"Pattern: {args.pattern}")
    print(f"Fill:    NaN -> {args.value}")
    print(f"Mode:    {'in-place' if args.inplace else ('copy to ' + str(output_dir.resolve()))}")
    print("=======================\n")

    total_files = 0
    total_replaced = 0

    for src in csv_files:
        dst = src if args.inplace else (output_dir / src.name)
        try:
            result = clean_csv_file(src, dst, args.value)
            total_files += 1
            total_replaced += result["replaced"]
            print(f"✓ {src.name}: replaced {result['replaced']} NaNs -> {dst.name}")
        except Exception as e:
            print(f"✗ {src.name}: error: {e}")

    print("\nSummary:")
    print(f"  Files processed: {total_files}")
    print(f"  NaNs replaced:  {total_replaced}")
    print("Done.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
