import pytest

from app.services.crawler import is_internal_url, normalise_url


@pytest.mark.parametrize(
    ("url", "expected"),
    [
        (
            "HTTPS://EXAMPLE.COM/Path",
            "https://example.com/Path",
        ),
        (
            "https://example.com/page#section",
            "https://example.com/page",
        ),
        (
            "http://example.com:80/",
            "http://example.com/",
        ),
        (
            "https://example.com:443/",
            "https://example.com/",
        ),
        (
            "https://example.com",
            "https://example.com/",
        ),
        (
            "https://example.com/page?search=test#section",
            "https://example.com/page?search=test",
        ),
    ],
)
def test_normalise_url(url, expected):
    assert normalise_url(url) == expected


def test_same_hostname_is_internal():
    assert is_internal_url(
        "https://example.com/about",
        "https://example.com/",
    )


def test_hostname_comparison_is_case_insensitive():
    assert is_internal_url(
        "https://EXAMPLE.COM/about",
        "https://example.com/",
    )


def test_different_hostname_is_external():
    assert not is_internal_url(
        "https://another.com/",
        "https://example.com/",
    )


def test_relative_url_is_not_internal():
    assert not is_internal_url(
        "/about",
        "https://example.com/",
    )
