import hashlib
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

# Query parameters that never change the article, only the tracking.
TRACKING_PARAMS = {
    "cmpid",
    "fbclid",
    "gclid",
    "ito",
    "msclkid",
    "ocid",
    "ref",
    "ref_src",
    "ref_url",
    "smid",
    "smtt",
    "utm_campaign",
    "utm_content",
    "utm_medium",
    "utm_source",
    "utm_term",
}


def normalize_url(url: str) -> str:
    """Canonicalize an article URL so the same story always hashes the same.

    Strips tracking parameters and fragments, lowercases scheme and host, and
    sorts the remaining query parameters so parameter order does not matter.
    """
    parts = urlsplit(url.strip())
    query = [(k, v) for k, v in parse_qsl(parts.query) if k.lower() not in TRACKING_PARAMS]
    query.sort()
    return urlunsplit(
        (parts.scheme.lower(), parts.netloc.lower(), parts.path, urlencode(query), "")
    )


def url_hash(url: str) -> str:
    """Return the deduplication key for an article URL (sha256 hex, 64 chars)."""
    return hashlib.sha256(normalize_url(url).encode("utf-8")).hexdigest()
