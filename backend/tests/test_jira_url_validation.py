import pytest

from app.core.jira_url_validation import normalize_jira_site_url, validate_cloud_id


@pytest.mark.parametrize("raw,expected", [
    ("acme.atlassian.net", "https://acme.atlassian.net"),
    ("http://acme.atlassian.net/", "https://acme.atlassian.net"),
    ("https://Acme.Atlassian.net", "https://acme.atlassian.net"),
    ("team.jira.com", "https://team.jira.com"),
])
def test_accepts_jira_cloud_hosts(raw, expected):
    assert normalize_jira_site_url(raw) == expected


@pytest.mark.parametrize("raw", [
    "", "169.254.169.254", "localhost:8000", "http://10.0.0.1/x",
    "evil.com", "acme.atlassian.net.evil.com", "atlassian.net",
    "https://user:pw@acme.atlassian.net", "acme.atlassian.net:8443",
    "acme.atlassian.net/path", "evil.com\\.atlassian.net", "a b.atlassian.net", "..atlassian.net", "https://evil.com#.atlassian.net",
])
def test_rejects_other_hosts(raw):
    with pytest.raises(ValueError):
        normalize_jira_site_url(raw)


def test_cloud_id_accepts_uuid():
    assert validate_cloud_id("1324a887-45db-1bf4-1e99-ef0ff456d421")


@pytest.mark.parametrize("raw", ["", "../admin", "a/b", "a?b=1", "a#b"])
def test_cloud_id_rejects_path_tricks(raw):
    with pytest.raises(ValueError):
        validate_cloud_id(raw)
