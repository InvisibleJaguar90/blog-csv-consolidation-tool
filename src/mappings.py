"""Column mappings and enum definitions for CSV consolidation."""

# Output schema - 12 columns in fixed order
OUTPUT_COLUMNS = [
    'domain_key',
    'platform_name',
    'main_url',
    'pitch_or_contact_url',
    'contact_email_or_form',
    'audience_niche',
    'accepts_sponsored',
    'accepts_guest_content',
    'outreach_status',
    'outreach_date_first',
    'outreach_date_last',
    'internal_notes'
]

# v1 (Airtable) column mappings
V1_COLUMNS = {
    'platform_name': 'Platform Name',
    'internal_notes': 'Internal Notes',
    'pipeline_status': 'Pipeline Status',
    'contact_link_email': 'Contact Link / Email',
    'bucket': 'Bucket',
    'audience_niche': 'Audience / Niche',
    'geographic_focus': 'Geographic Focus',
    'accepts_guest_content': 'Accepts Guest Content?',
    'contact_method': 'Contact Method',
    'outreach_date': 'Outreach Date',
    'last_outreach_date': 'Last Outreach Date',
    'outreach_angle': 'Outreach Angle',
    'outreach_angle_summary': 'Outreach Angle (Summary)',
    'outreach_playbook': 'Outreach Playbook',
    'qualification_checklist': 'Qualification Checklist',
    'guest_content_likelihood': 'Guest Content Likelihood',
    'platform_credibility': 'Platform Credibility',
    'combined_score': 'Combined Score',
    'attachments': 'Attachments'
}

# v2 (Google Sheets) column mappings
V2_COLUMNS = {
    'domain': 'Domain',
    'url': 'URL',
    'site_name': 'Site Name',
    'description': 'Description',
    'pitch_pages': 'Pitch Pages',
    'email_addresses': 'Email Addresses',
    'contact_forms': 'Contact Forms',
    'detected_signals': 'Detected Signals',
    'discovered_via': 'Discovered Via',
    'evidence_snippet': 'Evidence Snippet',
    'reviewer_notes': 'Reviewer Notes'
}

# Enum mappings for accepts_guest_content (from v1)
ACCEPTS_GUEST_CONTENT_MAP = {
    'Yes - Explicit': 'yes',
    'Sponsored Only': 'no',
    'Unknown': 'unknown',
    'Possible': 'unknown',
    'Maybe / Unclear': 'unknown',
    '': ''
}

# Enum mappings for accepts_sponsored (from v1)
# Based on "Bucket" and "Accepts Guest Content?" fields
BUCKET_TO_SPONSORED_MAP = {
    'sponsor likely': 'yes',
    'contribute likely': 'no',
    'unclear': 'unknown',
    '': ''
}

# Detected signals that indicate guest content acceptance (from v2)
GUEST_CONTENT_SIGNALS = [
    'contribute',
    'guest post',
    'guest posting',
    'write for us',
    'guest author',
    'guest blogging',
    'guest contributions',
    'guest writer',
    'become a contributor'
]

# Detected signals that indicate sponsored content (from v2)
SPONSORED_CONTENT_SIGNALS = [
    'sponsor',
    'advertise',
    'media kit',
    'advertising'
]


def map_accepts_guest_content_v1(value: str) -> str:
    """
    Map v1 "Accepts Guest Content?" field to standardized enum.

    Args:
        value: Raw value from v1 CSV

    Returns:
        Standardized value: "yes", "no", "unknown", or ""
    """
    if not value:
        return ""

    value = value.strip()
    return ACCEPTS_GUEST_CONTENT_MAP.get(value, 'unknown')


def map_accepts_sponsored_v1(bucket: str, accepts_guest: str) -> str:
    """
    Map v1 "Bucket" and "Accepts Guest Content?" fields to accepts_sponsored enum.

    Args:
        bucket: Value from "Bucket" column
        accepts_guest: Value from "Accepts Guest Content?" column

    Returns:
        "yes", "no", "unknown", or ""
    """
    # First check Accepts Guest Content for explicit "Sponsored Only"
    if accepts_guest and accepts_guest.strip() == 'Sponsored Only':
        return 'yes'

    # Then check bucket
    if bucket:
        bucket = bucket.strip()
        return BUCKET_TO_SPONSORED_MAP.get(bucket, 'unknown')

    return ""


def infer_accepts_guest_content_v2(detected_signals: str) -> str:
    """
    Infer accepts_guest_content from v2 "Detected Signals" field.

    Args:
        detected_signals: Comma or semicolon separated signal keywords

    Returns:
        "yes" if guest signals found, "unknown" otherwise
    """
    if not detected_signals:
        return ""

    signals_lower = detected_signals.lower()

    for signal in GUEST_CONTENT_SIGNALS:
        if signal in signals_lower:
            return 'yes'

    return 'unknown'


def infer_accepts_sponsored_v2(detected_signals: str) -> str:
    """
    Infer accepts_sponsored from v2 "Detected Signals" field.

    Args:
        detected_signals: Comma or semicolon separated signal keywords

    Returns:
        "unknown" if sponsored signals found (weak signal), "" otherwise
    """
    if not detected_signals:
        return ""

    signals_lower = detected_signals.lower()

    for signal in SPONSORED_CONTENT_SIGNALS:
        if signal in signals_lower:
            return 'unknown'  # Weak signal, don't override v1

    return ""
