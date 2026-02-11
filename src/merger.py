"""Merge logic for consolidating v1 and v2 rows by domain_key."""

from typing import List, Dict
from src.mappings import (
    OUTPUT_COLUMNS,
    V1_COLUMNS,
    V2_COLUMNS,
    map_accepts_guest_content_v1,
    map_accepts_sponsored_v1,
    infer_accepts_guest_content_v2,
    infer_accepts_sponsored_v2
)
from src.normalizer import is_valid_url, is_valid_email


def merge_multi_value_field(v1_value: str, v2_value: str, max_items: int = 3, separator: str = '; ') -> str:
    """
    Merge semicolon-separated lists, preserving v1 priority.

    1. Split both values on separator
    2. Deduplicate (case-insensitive for URLs)
    3. Preserve v1 items first, add v2 items up to max_items
    4. Join with separator

    Args:
        v1_value: Value from v1 (takes priority)
        v2_value: Value from v2
        max_items: Maximum items to include
        separator: Separator string (default '; ')

    Returns:
        Merged string with unique values
    """
    items = []
    seen = set()

    # Process v1 values first
    if v1_value:
        for item in v1_value.split(';'):
            item = item.strip()
            if item:
                item_lower = item.lower()
                if item_lower not in seen:
                    items.append(item)
                    seen.add(item_lower)

    # Add v2 values if space remains
    if v2_value and len(items) < max_items:
        for item in v2_value.split(';'):
            item = item.strip()
            if item:
                item_lower = item.lower()
                if item_lower not in seen and len(items) < max_items:
                    items.append(item)
                    seen.add(item_lower)

    return separator.join(items)


def merge_notes(v1_notes: str, v2_evidence: str, v2_reviewer: str, v2_discovered: str) -> str:
    """
    Merge internal notes from v1 and v2 evidence.

    Format: "{v1_notes} | Discovered via: {v2_discovered}. {v2_reviewer}. Evidence: {v2_evidence}"

    Args:
        v1_notes: Internal notes from v1
        v2_evidence: Evidence snippet from v2
        v2_reviewer: Reviewer notes from v2
        v2_discovered: Discovered via from v2

    Returns:
        Merged notes string
    """
    parts = []

    # Add v1 notes first
    if v1_notes and v1_notes.strip():
        parts.append(v1_notes.strip())

    # Build v2 evidence section
    v2_parts = []
    if v2_discovered and v2_discovered.strip():
        v2_parts.append(f"Discovered via: {v2_discovered.strip()}")

    if v2_reviewer and v2_reviewer.strip():
        v2_parts.append(v2_reviewer.strip())

    if v2_evidence and v2_evidence.strip():
        # Truncate long evidence snippets
        evidence = v2_evidence.strip()
        if len(evidence) > 200:
            evidence = evidence[:197] + "..."
        v2_parts.append(f"Evidence: {evidence}")

    if v2_parts:
        parts.append('. '.join(v2_parts))

    return ' | '.join(parts)


def merge_entity(domain_key: str, v1_row: Dict[str, str] = None, v2_rows: List[Dict[str, str]] = None) -> Dict[str, str]:
    """
    Merge v1 row with v2 rows for same domain_key.

    Applies precedence rules:
    - v1 curated fields always take priority
    - v2 provides discovery evidence and augments empty v1 fields
    - Multi-value fields: union with v1 priority

    Args:
        domain_key: The shared domain key
        v1_row: Single v1 dict (or None if domain only in v2)
        v2_rows: List of v2 dicts (may be empty)

    Returns:
        Merged output dict with 12 columns
    """
    if v2_rows is None:
        v2_rows = []

    # Initialize output with empty values for all 12 columns
    output = {col: '' for col in OUTPUT_COLUMNS}

    # Set domain_key (same for all)
    output['domain_key'] = domain_key

    # 1. platform_name: v1 > v2
    if v1_row and v1_row.get('Platform Name'):
        output['platform_name'] = v1_row['Platform Name']
    elif v2_rows and v2_rows[0].get('Site Name'):
        output['platform_name'] = v2_rows[0]['Site Name']

    # 2. main_url: construct from domain_key (prefer this for consistency)
    # Only use v2 URL if domain_key looks unusual (fallback case)
    if domain_key and not domain_key.startswith('http'):
        output['main_url'] = f"https://{domain_key}"
    elif v2_rows and v2_rows[0].get('URL'):
        output['main_url'] = v2_rows[0]['URL']

    # 3. pitch_or_contact_url: merge v1 contact link + v2 pitch pages
    v1_contact = v1_row.get('Contact Link / Email', '') if v1_row else ''
    v1_pitch = v1_contact if is_valid_url(v1_contact) else ''

    v2_pitch = ''
    if v2_rows:
        # Collect all pitch pages from v2 rows
        pitch_pages = []
        for v2_row in v2_rows:
            if v2_row.get('Pitch Pages'):
                pitch_pages.append(v2_row['Pitch Pages'])
        v2_pitch = '; '.join(pitch_pages)

    output['pitch_or_contact_url'] = merge_multi_value_field(v1_pitch, v2_pitch, max_items=3)

    # 4. contact_email_or_form: merge v1 email + v2 emails/forms
    v1_email = v1_contact if is_valid_email(v1_contact) else ''

    v2_contact = ''
    if v2_rows:
        # Collect emails first, then forms
        emails = []
        forms = []
        for v2_row in v2_rows:
            if v2_row.get('Email Addresses'):
                emails.append(v2_row['Email Addresses'])
            if v2_row.get('Contact Forms'):
                forms.append(v2_row['Contact Forms'])

        # Prefer emails over forms
        if emails:
            v2_contact = '; '.join(emails)
        elif forms:
            v2_contact = '; '.join(forms)

    output['contact_email_or_form'] = merge_multi_value_field(v1_email, v2_contact, max_items=3)

    # 5. audience_niche: v1 only (v2 doesn't have this)
    if v1_row and v1_row.get('Audience / Niche'):
        output['audience_niche'] = v1_row['Audience / Niche']

    # 6. accepts_sponsored: v1 > v2 inference
    v1_sponsored = ''
    if v1_row:
        bucket = v1_row.get('Bucket', '')
        accepts_guest = v1_row.get('Accepts Guest Content?', '')
        v1_sponsored = map_accepts_sponsored_v1(bucket, accepts_guest)

    v2_sponsored = ''
    if v2_rows and v2_rows[0].get('Detected Signals'):
        v2_sponsored = infer_accepts_sponsored_v2(v2_rows[0]['Detected Signals'])

    # v1 takes precedence unless it's "unknown" or empty
    if v1_sponsored and v1_sponsored not in ['unknown', '']:
        output['accepts_sponsored'] = v1_sponsored
    elif v2_sponsored:
        output['accepts_sponsored'] = v2_sponsored
    elif v1_sponsored:
        output['accepts_sponsored'] = v1_sponsored

    # 7. accepts_guest_content: v1 > v2 inference
    v1_guest = ''
    if v1_row and v1_row.get('Accepts Guest Content?'):
        v1_guest = map_accepts_guest_content_v1(v1_row['Accepts Guest Content?'])

    v2_guest = ''
    if v2_rows and v2_rows[0].get('Detected Signals'):
        v2_guest = infer_accepts_guest_content_v2(v2_rows[0]['Detected Signals'])

    # v1 takes precedence unless it's "unknown" or empty
    if v1_guest and v1_guest not in ['unknown', '']:
        output['accepts_guest_content'] = v1_guest
    elif v2_guest:
        output['accepts_guest_content'] = v2_guest
    elif v1_guest:
        output['accepts_guest_content'] = v1_guest

    # 8. outreach_status: v1 only
    if v1_row and v1_row.get('Pipeline Status'):
        output['outreach_status'] = v1_row['Pipeline Status']

    # 9. outreach_date_first: v1 only
    if v1_row and v1_row.get('Outreach Date'):
        output['outreach_date_first'] = v1_row['Outreach Date']

    # 10. outreach_date_last: v1 only
    if v1_row and v1_row.get('Last Outreach Date'):
        output['outreach_date_last'] = v1_row['Last Outreach Date']

    # 11. internal_notes: merge v1 notes + v2 evidence
    v1_notes = v1_row.get('Internal Notes', '') if v1_row else ''

    v2_evidence = ''
    v2_reviewer = ''
    v2_discovered = ''
    if v2_rows:
        # Use first v2 row for evidence
        v2_evidence = v2_rows[0].get('Evidence Snippet', '')
        v2_reviewer = v2_rows[0].get('Reviewer Notes', '')
        v2_discovered = v2_rows[0].get('Discovered Via', '')

    output['internal_notes'] = merge_notes(v1_notes, v2_evidence, v2_reviewer, v2_discovered)

    return output


def group_by_domain(v1_rows: List[Dict[str, str]], v2_rows: List[Dict[str, str]]) -> Dict[str, Dict]:
    """
    Group v1 and v2 rows by domain_key.

    Returns dict mapping domain_key -> {'v1': row or None, 'v2': [rows]}

    Args:
        v1_rows: List of v1 row dicts (with 'domain_key' added)
        v2_rows: List of v2 row dicts (with 'domain_key' added)

    Returns:
        Dict mapping domain_key to {'v1': row, 'v2': [rows]}
    """
    grouped = {}

    # Add v1 rows
    for row in v1_rows:
        domain_key = row.get('domain_key', '').strip()
        if not domain_key:
            continue

        if domain_key not in grouped:
            grouped[domain_key] = {'v1': None, 'v2': []}

        # Handle potential duplicate v1 rows for same domain (unlikely)
        if grouped[domain_key]['v1'] is None:
            grouped[domain_key]['v1'] = row
        else:
            print(f"Warning: Multiple v1 rows for domain: {domain_key}")
            # Keep the first one

    # Add v2 rows
    for row in v2_rows:
        domain_key = row.get('domain_key', '').strip()
        if not domain_key:
            continue

        if domain_key not in grouped:
            grouped[domain_key] = {'v1': None, 'v2': []}

        grouped[domain_key]['v2'].append(row)

    return grouped


def merge_all(v1_rows: List[Dict[str, str]], v2_rows: List[Dict[str, str]]) -> List[Dict[str, str]]:
    """
    Main merge function: group by domain_key and merge each group.

    Args:
        v1_rows: List of v1 row dicts (with 'domain_key' added)
        v2_rows: List of v2 row dicts (with 'domain_key' added)

    Returns:
        List of merged output dicts, one per unique domain_key
    """
    grouped = group_by_domain(v1_rows, v2_rows)

    merged_rows = []
    for domain_key, group in grouped.items():
        merged_row = merge_entity(domain_key, group['v1'], group['v2'])
        merged_rows.append(merged_row)

    return merged_rows
