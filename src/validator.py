"""Validation checks for consolidated output."""

from typing import List, Dict


def validate_no_duplicate_keys(rows: List[Dict[str, str]]) -> None:
    """
    Check that no duplicate domain_key exists in output.

    Args:
        rows: List of output row dicts

    Raises:
        ValueError: If duplicate domain_key found
    """
    domain_keys = [row.get('domain_key', '') for row in rows]
    domain_keys_set = set(domain_keys)

    if len(domain_keys) != len(domain_keys_set):
        # Find duplicates
        seen = set()
        duplicates = []
        for key in domain_keys:
            if key in seen:
                duplicates.append(key)
            seen.add(key)

        raise ValueError(f"Duplicate domain_key found: {', '.join(set(duplicates))}")


def validate_url_presence(rows: List[Dict[str, str]]) -> None:
    """
    Check that every row has at least one URL.

    Args:
        rows: List of output row dicts

    Raises:
        ValueError: If row has no URLs
    """
    for i, row in enumerate(rows):
        main_url = row.get('main_url', '').strip()
        pitch_url = row.get('pitch_or_contact_url', '').strip()

        if not main_url and not pitch_url:
            domain_key = row.get('domain_key', '<unknown>')
            raise ValueError(f"Row {i+1} (domain: {domain_key}) has no URLs")


def validate_enum_fields(rows: List[Dict[str, str]]) -> None:
    """
    Check that enum fields contain valid values.

    Valid values:
    - accepts_sponsored: yes, no, unknown, or empty
    - accepts_guest_content: yes, no, unknown, or empty

    Args:
        rows: List of output row dicts

    Raises:
        ValueError: If enum field has invalid value
    """
    valid_enum_values = {'yes', 'no', 'unknown', ''}

    for i, row in enumerate(rows):
        domain_key = row.get('domain_key', '<unknown>')

        # Check accepts_sponsored
        accepts_sponsored = row.get('accepts_sponsored', '').strip()
        if accepts_sponsored not in valid_enum_values:
            raise ValueError(
                f"Row {i+1} (domain: {domain_key}) has invalid accepts_sponsored: '{accepts_sponsored}'"
            )

        # Check accepts_guest_content
        accepts_guest = row.get('accepts_guest_content', '').strip()
        if accepts_guest not in valid_enum_values:
            raise ValueError(
                f"Row {i+1} (domain: {domain_key}) has invalid accepts_guest_content: '{accepts_guest}'"
            )


def validate_non_empty_domain_key(rows: List[Dict[str, str]]) -> None:
    """
    Check that no row has empty domain_key.

    Args:
        rows: List of output row dicts

    Raises:
        ValueError: If row has empty domain_key
    """
    for i, row in enumerate(rows):
        domain_key = row.get('domain_key', '').strip()
        if not domain_key:
            platform_name = row.get('platform_name', '<unknown>')
            raise ValueError(f"Row {i+1} (platform: {platform_name}) has empty domain_key")


def validate_all(rows: List[Dict[str, str]]) -> None:
    """
    Run all validation checks.

    Args:
        rows: List of output row dicts

    Raises:
        ValueError: If any validation fails
    """
    validate_non_empty_domain_key(rows)
    validate_no_duplicate_keys(rows)
    validate_url_presence(rows)
    validate_enum_fields(rows)

    print(f"✓ Validation passed: {len(rows)} rows")
