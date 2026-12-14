"""Validation of user-influenced Jira identifiers before they reach outbound HTTP requests."""
import re
from urllib.parse import urlsplit

_JIRA_CLOUD_SUFFIXES = (".atlassian.net", ".jira.com")
_HOST_RE = re.compile(r"^[a-z0-9-]+(\.[a-z0-9-]+)+$")
_CLOUD_ID_RE = re.compile(r"^[A-Za-z0-9-]{1,64}$")


def normalize_jira_site_url(raw: str) -> str:
    """Return a safe ``https://<site>.atlassian.net`` URL or raise ValueError.

    Only Jira Cloud hostnames are accepted, so a user cannot make the server
    call internal addresses. Credentials, ports, paths and query strings are rejected.
    """
    value = (raw or "").strip().rstrip("/")
    if not value:
        raise ValueError("Jira site URL is required")
    if value.lower().startswith("http://"):
        value = value[len("http://"):]
    if "://" not in value:
        value = f"https://{value}"
    parts = urlsplit(value)
    host = (parts.hostname or "").lower()
    if parts.scheme != "https" or parts.username or parts.password or parts.port:
        raise ValueError("Invalid Jira site URL")
    if parts.path not in ("", "/") or parts.query or parts.fragment:
        raise ValueError("Invalid Jira site URL")
    if not _HOST_RE.fullmatch(host) or not any(host.endswith(s) and len(host) > len(s) for s in _JIRA_CLOUD_SUFFIXES):
        raise ValueError("Jira site URL must be an Atlassian Cloud address")
    return f"https://{host}"


def validate_cloud_id(cloud_id: str) -> str:
    """Return the cloud id if it is a plain identifier, else raise ValueError."""
    if not cloud_id or not _CLOUD_ID_RE.fullmatch(cloud_id):
        raise ValueError("Invalid Jira cloud id")
    return cloud_id
