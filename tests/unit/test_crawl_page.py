from unittest.mock import patch

import httpx
import pytest

from app.services.crawler import crawl_page


def make_response(url, html, content_type="text/html"):
    return httpx.Response(
        status_code=200,
        headers={"content-type": content_type},
        text=html,
        request=httpx.Request("GET", url),
    )


@patch("app.services.crawler.httpx.get")
def test_crawl_page_extracts_html_content(mock_get):
    url = "https://example.com/"
    html = """
    <html>
        <head>
            <title> Example Website </title>
            <meta name="description" content="Example description">
            <meta name="robots" content="noindex, follow">
            <link rel="canonical" href="/canonical">
        </head>
        <body>
            <h1> Main Heading </h1>
            <h2> Sub Heading </h2>
            <a href="/about"> About Us </a>
            <a href="https://another.com/"> External </a>
            <img src="/image.jpg" alt="Example image">
            <img src="/missing.jpg">
        </body>
    </html>
    """
    mock_get.return_value = make_response(url, html)

    result = crawl_page(url)

    assert result["title"] == "Example Website"
    assert result["meta_description"] == "Example description"
    assert result["robots"] == "noindex, follow"
    assert result["canonical_url"] == "https://example.com/canonical"

    assert result["headings"] == [
        {"tag": "h1", "text": "Main Heading"},
        {"tag": "h2", "text": "Sub Heading"},
    ]

    assert result["links"] == [
        {
            "url": "https://example.com/about",
            "text": "About Us",
            "type": "internal",
        },
        {
            "url": "https://another.com/",
            "text": "External",
            "type": "external",
        },
    ]

    assert result["images"][0]["has_alt"] is True
    assert result["images"][1]["has_alt"] is False

    assert result["statistics"]["total_headings"] == 2
    assert result["statistics"]["total_links"] == 2
    assert result["statistics"]["total_images"] == 2
    assert result["statistics"]["images_missing_alt"] == 1

    mock_get.assert_called_once_with(
        url,
        timeout=10,
        follow_redirects=True,
    )


@patch("app.services.crawler.httpx.get")
def test_crawl_page_handles_missing_metadata(mock_get):
    url = "https://example.com/"
    html = "<html><body><p>Hello</p></body></html>"
    mock_get.return_value = make_response(url, html)

    result = crawl_page(url)

    assert result["title"] is None
    assert result["meta_description"] is None
    assert result["canonical_url"] is None
    assert result["robots"] == ""
    assert result["headings"] == []
    assert result["links"] == []
    assert result["images"] == []


@patch("app.services.crawler.httpx.get")
def test_crawl_page_rejects_non_html_response(mock_get):
    url = "https://example.com/file.pdf"
    mock_get.return_value = make_response(
        url,
        "PDF content",
        content_type="application/pdf",
    )

    with pytest.raises(ValueError, match="Only HTML pages are supported"):
        crawl_page(url)


@patch("app.services.crawler.httpx.get")
def test_crawl_page_raises_http_status_error(mock_get):
    url = "https://example.com/missing"
    mock_get.return_value = httpx.Response(
        status_code=404,
        request=httpx.Request("GET", url),
    )

    with pytest.raises(httpx.HTTPStatusError):
        crawl_page(url)


@patch("app.services.crawler.httpx.get")
def test_crawl_page_propagates_connection_error(mock_get):
    url = "https://example.com/"
    mock_get.side_effect = httpx.ConnectError("Connection failed")

    with pytest.raises(httpx.ConnectError):
        crawl_page(url)
