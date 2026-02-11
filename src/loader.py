"""CSV loading utilities with UTF-8 BOM handling."""

import csv
from typing import List, Dict


def load_csv(filepath: str) -> List[Dict[str, str]]:
    """
    Load CSV file with UTF-8 encoding and BOM handling.

    - Handles UTF-8 BOM (﻿) if present
    - Normalizes header names (strips whitespace)
    - Trims whitespace from all cell values
    - Returns list of dicts (one per row)

    Args:
        filepath: Path to CSV file

    Returns:
        List of dictionaries, one per data row

    Raises:
        FileNotFoundError: If file doesn't exist
        csv.Error: If CSV is malformed
    """
    rows = []

    try:
        with open(filepath, 'r', encoding='utf-8-sig') as f:
            # utf-8-sig automatically removes BOM if present
            reader = csv.DictReader(f)

            # Normalize field names (strip whitespace)
            if reader.fieldnames:
                reader.fieldnames = [name.strip() for name in reader.fieldnames]

            for row in reader:
                # Trim whitespace from all values
                cleaned_row = {k: v.strip() if v else '' for k, v in row.items()}
                rows.append(cleaned_row)

    except FileNotFoundError:
        raise FileNotFoundError(f"CSV file not found: {filepath}")
    except csv.Error as e:
        raise csv.Error(f"Error reading CSV {filepath}: {e}")

    return rows


def load_v1_csv(filepath: str) -> List[Dict[str, str]]:
    """
    Load v1 (Airtable) CSV file.

    Wrapper around load_csv() with v1-specific validation.

    Args:
        filepath: Path to v1 CSV file

    Returns:
        List of row dictionaries
    """
    rows = load_csv(filepath)

    # Verify expected v1 columns exist
    expected_columns = ['Platform Name', 'Contact Link / Email']
    if rows:
        first_row = rows[0]
        for col in expected_columns:
            if col not in first_row:
                print(f"Warning: Expected column '{col}' not found in v1 CSV")

    return rows


def load_v2_csv(filepath: str) -> List[Dict[str, str]]:
    """
    Load v2 (Google Sheets) CSV file.

    Wrapper around load_csv() with v2-specific validation.

    Args:
        filepath: Path to v2 CSV file

    Returns:
        List of row dictionaries
    """
    rows = load_csv(filepath)

    # Verify expected v2 columns exist
    expected_columns = ['Domain', 'URL', 'Site Name']
    if rows:
        first_row = rows[0]
        for col in expected_columns:
            if col not in first_row:
                print(f"Warning: Expected column '{col}' not found in v2 CSV")

    return rows
