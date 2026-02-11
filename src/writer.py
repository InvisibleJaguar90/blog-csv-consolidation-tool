"""CSV output writer with stable sorting."""

import csv
from typing import List, Dict
from src.mappings import OUTPUT_COLUMNS


def write_master_csv(rows: List[Dict[str, str]], output_path: str) -> None:
    """
    Write consolidated rows to master CSV.

    - Exact column order (OUTPUT_COLUMNS)
    - UTF-8 encoding
    - Sorted by domain_key (alphabetically)

    Args:
        rows: List of merged output dicts
        output_path: Path to output CSV file

    Raises:
        IOError: If file cannot be written
    """
    # Sort rows by domain_key (stable alphabetical sort)
    sorted_rows = sorted(rows, key=lambda r: r.get('domain_key', '').lower())

    try:
        with open(output_path, 'w', encoding='utf-8', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=OUTPUT_COLUMNS)

            # Write header
            writer.writeheader()

            # Write data rows
            for row in sorted_rows:
                # Ensure all columns present (fill missing with empty string)
                output_row = {col: row.get(col, '') for col in OUTPUT_COLUMNS}
                writer.writerow(output_row)

        print(f"✓ Master CSV written: {output_path}")
        print(f"  Total rows: {len(sorted_rows)}")

    except IOError as e:
        raise IOError(f"Error writing CSV to {output_path}: {e}")
