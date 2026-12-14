from unittest.mock import patch

from app.services.crawler import crawl_website

BASE_URL = "https://example.com/"


def make_page(url, links=None):
    return {
        "url": url,
        "links": links or [],
    }


@patch("app.services.crawler.crawl_page")
def test_crawl_website_uses_breadth_first_order(mock_crawl):
    pages = {
        BASE_URL: make_page(
            BASE_URL,
            [
                {"url": "https://example.com/a"},
                {"url": "https://example.com/b"},
            ],
        ),
        "https://example.com/a": make_page(
            "https://example.com/a",
            [{"url": "https://example.com/c"}],
        ),
        "https://example.com/b": make_page(
            "https://example.com/b",
        ),
        "https://example.com/c": make_page(
            "https://example.com/c",
        ),
    }
    mock_crawl.side_effect = lambda url: pages[url].copy()

    result = crawl_website(BASE_URL, max_pages=10, max_depth=2)

    assert [page["url"] for page in result["pages"]] == [
        BASE_URL,
        "https://example.com/a",
        "https://example.com/b",
        "https://example.com/c",
    ]

    assert [page["depth"] for page in result["pages"]] == [0, 1, 1, 2]


@patch("app.services.crawler.crawl_page")
def test_crawl_website_skips_duplicate_links(mock_crawl):
    mock_crawl.side_effect = [
        make_page(
            BASE_URL,
            [
                {"url": "https://example.com/about"},
                {"url": "https://example.com/about"},
            ],
        ),
        make_page("https://example.com/about"),
    ]

    result = crawl_website(BASE_URL)

    assert result["total_pages_crawled"] == 2
    assert mock_crawl.call_count == 2


@patch("app.services.crawler.crawl_page")
def test_crawl_website_skips_external_links(mock_crawl):
    mock_crawl.return_value = make_page(
        BASE_URL,
        [{"url": "https://another.com/page"}],
    )

    result = crawl_website(BASE_URL)

    assert result["total_pages_crawled"] == 1
    assert mock_crawl.call_count == 1


@patch("app.services.crawler.crawl_page")
def test_crawl_website_respects_max_pages(mock_crawl):
    mock_crawl.side_effect = [
        make_page(
            BASE_URL,
            [
                {"url": "https://example.com/a"},
                {"url": "https://example.com/b"},
            ],
        ),
        make_page("https://example.com/a"),
    ]

    result = crawl_website(BASE_URL, max_pages=2)

    assert result["total_pages_crawled"] == 2
    assert mock_crawl.call_count == 2


@patch("app.services.crawler.crawl_page")
def test_crawl_website_respects_max_depth(mock_crawl):
    mock_crawl.side_effect = [
        make_page(
            BASE_URL,
            [{"url": "https://example.com/a"}],
        ),
        make_page(
            "https://example.com/a",
            [{"url": "https://example.com/b"}],
        ),
    ]

    result = crawl_website(BASE_URL, max_pages=10, max_depth=1)

    assert result["total_pages_crawled"] == 2
    assert [page["depth"] for page in result["pages"]] == [0, 1]
    assert mock_crawl.call_count == 2


@patch("app.services.crawler.crawl_page")
def test_crawl_website_records_failed_pages_and_continues(mock_crawl):
    mock_crawl.side_effect = [
        make_page(
            BASE_URL,
            [
                {"url": "https://example.com/a"},
                {"url": "https://example.com/b"},
            ],
        ),
        RuntimeError("Page unavailable"),
        make_page("https://example.com/b"),
    ]

    result = crawl_website(BASE_URL)

    assert result["total_pages_crawled"] == 2
    assert result["total_pages_failed"] == 1
    assert result["failed_pages"][0]["url"] == "https://example.com/a"
    assert result["failed_pages"][0]["error"] == "Page unavailable"
    assert mock_crawl.call_count == 3
