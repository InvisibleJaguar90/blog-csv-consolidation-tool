"""URL and domain normalization functions for deduplication."""

import re


def normalize_url(url: str) -> str:
    """
    Extract effective domain from URL.

    Examples:
        "https://www.dezeen.com/submit/" → "dezeen.com"
        "HTTP://DWELL.COM/page?x=1" → "dwell.com"
        "www.example.com" → "example.com"
        "10.10.115.38/page" → "10.10.115.38"

    Args:
        url: URL string to normalize

    Returns:
        Normalized domain string or empty string if invalid
    """
    if not url or not isinstance(url, str):
        return ""

    url = url.strip().lower()

    if not url:
        return ""

    # Remove protocol
    url = re.sub(r'^https?://', '', url)

    # Remove www. prefix
    url = re.sub(r'^www\.', '', url)

    # Extract hostname (text before first / or ?)
    match = re.match(r'^([^/?]+)', url)
    if match:
        domain = match.group(1)
        # Remove port if present
        domain = re.sub(r':\d+$', '', domain)
        return domain

    return ""


def extract_domain_from_email(email: str) -> str:
    """
    Extract domain from email address.

    Examples:
        "editor@ecoideaz.com" → "ecoideaz.com"
        "contact@example.co.uk" → "example.co.uk"

    Args:
        email: Email address string

    Returns:
        Domain part after @ or empty string
    """
    if not email or not isinstance(email, str):
        return ""

    email = email.strip().lower()

    if '@' in email and not email.startswith('http'):
        parts = email.split('@')
        if len(parts) == 2:
            domain = parts[1].strip()
            # Remove www. if present (unusual but possible)
            domain = re.sub(r'^www\.', '', domain)
            return domain

    return ""


def extract_domain_key_v1(row: dict) -> str:
    """
    Extract domain_key from v1 (Airtable) row.

    Priority:
    1. If "Contact Link / Email" is a URL, extract domain
    2. If "Contact Link / Email" is an email, extract domain part
    3. If extraction fails, use raw value as fallback (user preference)

    Args:
        row: Dict representing v1 CSV row

    Returns:
        domain_key string
    """
    contact = row.get('Contact Link / Email', '').strip()

    if not contact:
        # Fallback: use raw value (empty in this case)
        return ""

    # Try URL extraction first
    if contact.startswith('http'):
        domain = normalize_url(contact)
        if domain:
            return domain

    # Try email extraction
    if '@' in contact:
        domain = extract_domain_from_email(contact)
        if domain:
            return domain

    # Fallback: use raw value (user preference for edge cases)
    # Clean it up a bit but keep it as-is
    return contact.lower().strip()


def extract_domain_key_v2(row: dict) -> str:
    """
    Extract domain_key from v2 (Google Sheets) row.

    Priority:
    1. Use "Domain" field directly (already normalized in source)
    2. Extract from "URL" field
    3. Return empty if both fail

    Args:
        row: Dict representing v2 CSV row

    Returns:
        domain_key string
    """
    domain = row.get('Domain', '').strip()
    if domain:
        # Domain field may already be normalized or may need normalization
        normalized = normalize_url(domain) if domain.startswith('http') else domain.lower().replace('www.', '')
        if normalized:
            return normalized

    # Try URL field
    url = row.get('URL', '').strip()
    if url:
        domain = normalize_url(url)
        if domain:
            return domain

    return ""


def is_valid_url(url: str) -> bool:
    """
    Check if a string is a valid URL.

    Args:
        url: String to validate

    Returns:
        True if valid URL, False otherwise
    """
    if not url or not isinstance(url, str):
        return False

    url = url.strip().lower()
    return bool(re.match(r'https?://[\w.-]+', url))


def is_valid_email(email: str) -> bool:
    """
    Check if a string is a valid email address.

    Args:
        email: String to validate

    Returns:
        True if valid email, False otherwise
    """
    if not email or not isinstance(email, str):
        return False

    email = email.strip()
    # Simple email validation
    return bool(re.match(r'^[^@]+@[^@]+\.[^@]+$', email))
