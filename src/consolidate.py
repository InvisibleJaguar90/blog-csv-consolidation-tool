"""Main CLI entry point for Blog CSV Consolidation Tool."""

import argparse
import sys
from pathlib import Path

from src.loader import load_v1_csv, load_v2_csv
from src.normalizer import extract_domain_key_v1, extract_domain_key_v2
from src.merger import merge_all
from src.validator import validate_all
from src.writer import write_master_csv


def parse_args():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description='Consolidate blog prospect CSV files into a master dataset'
    )

    parser.add_argument(
        '--input-v1',
        default='input/v1_airtable.csv',
        help='Path to v1 (Airtable) CSV file (default: input/v1_airtable.csv)'
    )

    parser.add_argument(
        '--input-v2',
        default='input/v2_google.csv',
        help='Path to v2 (Google Sheets) CSV file (default: input/v2_google.csv)'
    )

    parser.add_argument(
        '--output',
        default='output/master.csv',
        help='Path to output master CSV file (default: output/master.csv)'
    )

    parser.add_argument(
        '--verbose',
        action='store_true',
        help='Print detailed merge decisions'
    )

    return parser.parse_args()


def main():
    """
    Main processing pipeline:
    1. Parse arguments
    2. Load v1 and v2 CSVs
    3. Extract domain_keys
    4. Merge by domain_key
    5. Validate
    6. Write output
    """
    args = parse_args()

    print("=" * 60)
    print("Blog CSV Consolidation Tool")
    print("=" * 60)

    # Step 1: Load CSV files
    print("\n[1/6] Loading CSV files...")
    try:
        v1_rows = load_v1_csv(args.input_v1)
        print(f"  ✓ Loaded v1: {len(v1_rows)} rows from {args.input_v1}")
    except FileNotFoundError as e:
        print(f"  ✗ Error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"  ✗ Error loading v1: {e}", file=sys.stderr)
        sys.exit(3)

    try:
        v2_rows = load_v2_csv(args.input_v2)
        print(f"  ✓ Loaded v2: {len(v2_rows)} rows from {args.input_v2}")
    except FileNotFoundError as e:
        print(f"  ✗ Error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"  ✗ Error loading v2: {e}", file=sys.stderr)
        sys.exit(3)

    # Step 2: Extract domain_keys
    print("\n[2/6] Extracting domain keys...")
    for row in v1_rows:
        row['domain_key'] = extract_domain_key_v1(row)

    for row in v2_rows:
        row['domain_key'] = extract_domain_key_v2(row)

    # Filter out rows with empty domain_key
    v1_with_keys = [r for r in v1_rows if r['domain_key']]
    v2_with_keys = [r for r in v2_rows if r['domain_key']]

    skipped_v1 = len(v1_rows) - len(v1_with_keys)
    skipped_v2 = len(v2_rows) - len(v2_with_keys)

    print(f"  ✓ v1: {len(v1_with_keys)} rows with valid domain_key")
    if skipped_v1 > 0:
        print(f"    ⚠ Skipped {skipped_v1} v1 rows with missing/invalid domain")

    print(f"  ✓ v2: {len(v2_with_keys)} rows with valid domain_key")
    if skipped_v2 > 0:
        print(f"    ⚠ Skipped {skipped_v2} v2 rows with missing/invalid domain")

    # Step 3: Count unique domains
    print("\n[3/6] Analyzing domain overlap...")
    v1_domains = set(r['domain_key'] for r in v1_with_keys)
    v2_domains = set(r['domain_key'] for r in v2_with_keys)
    overlap = v1_domains & v2_domains

    print(f"  ✓ Unique v1 domains: {len(v1_domains)}")
    print(f"  ✓ Unique v2 domains: {len(v2_domains)}")
    print(f"  ✓ Overlapping domains: {len(overlap)}")
    print(f"  ✓ Expected output rows: {len(v1_domains | v2_domains)}")

    # Step 4: Merge
    print("\n[4/6] Merging data by domain_key...")
    try:
        merged_rows = merge_all(v1_with_keys, v2_with_keys)
        print(f"  ✓ Merged into {len(merged_rows)} unique domains")
    except Exception as e:
        print(f"  ✗ Error during merge: {e}", file=sys.stderr)
        sys.exit(3)

    # Step 5: Validate
    print("\n[5/6] Validating output...")
    try:
        validate_all(merged_rows)
    except ValueError as e:
        print(f"  ✗ Validation failed: {e}", file=sys.stderr)
        sys.exit(2)
    except Exception as e:
        print(f"  ✗ Error during validation: {e}", file=sys.stderr)
        sys.exit(3)

    # Step 6: Write output
    print("\n[6/6] Writing master CSV...")
    try:
        # Ensure output directory exists
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        write_master_csv(merged_rows, args.output)
    except IOError as e:
        print(f"  ✗ Error writing output: {e}", file=sys.stderr)
        sys.exit(3)

    print("\n" + "=" * 60)
    print("✓ Consolidation complete!")
    print("=" * 60)
    print(f"\nMaster CSV: {args.output}")
    print(f"Total unique domains: {len(merged_rows)}")
    print(f"  - From v1 only: {len(v1_domains - v2_domains)}")
    print(f"  - From v2 only: {len(v2_domains - v1_domains)}")
    print(f"  - Merged (overlap): {len(overlap)}")

    sys.exit(0)


if __name__ == '__main__':
    main()
