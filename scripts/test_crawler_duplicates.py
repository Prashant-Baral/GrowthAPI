from pprint import pprint

from app.services.crawler import crawl_page, normalise_url, is_internal_url ,crawl_website

"""
if __name__ == "__main__":

    website = "https://books.toscrape.com/"

    result = crawl_page(website)

    pprint(result)

urls = ["HTTPS://Books.Toscrape.com/#reviews","http://example.com:80/books","https://example.com:443/books","https://example.com/books?page=2#top"]
for i in urls:
        print(normalize_url(i))

base_url = "https://books.toscrape.com/"

test_urls = [
    "https://books.toscrape.com/catalogue/page-2.html",
    "https://books.toscrape.com/catalogue/page-3.html",
    "https://google.com/",
    "https://github.com/",
    "https://books.toscrape.com.evil.com/",
]

for url in test_urls:
    print(url, is_internal_url(url, base_url))






from collections import deque

queue = deque()
queue.append("https://books.toscrape.com/")
queue.append("https://books.toscrape.com/catalogue/page-2.html")
queue.append("https://books.toscrape.com/catalogue/page-3.html")
queue.append("https://books.toscrape.com/catalogue/page-4.html")

next_url = queue.popleft()
print(next_url)
print(queue)


"""

from unittest.mock import patch
from app.services.crawler import crawl_website


fake_website = {
    "https://example.com/": {
        "title": "Home",
        "links": [
            {"url": "https://example.com/a"},
            {"url": "https://example.com/b"},
            {"url": "https://example.com/a"},  # Duplicate
        ]
    },
    "https://example.com/a": {
        "title": "Page A",
        "links": [
            {"url": "https://example.com/shared"},
        ]
    },
    "https://example.com/b": {
        "title": "Page B",
        "links": [
            {"url": "https://example.com/shared"},  # Duplicate
        ]
    },
    "https://example.com/shared": {
        "title": "Shared Page",
        "links": []
    }
}


calls = []


def fake_crawl_page(url):
    calls.append(url)

    return {
        "url": url,
        "title": fake_website[url]["title"],
        "links": fake_website[url]["links"],
    }


if __name__ == "__main__":

    with patch(
        "app.services.crawler.crawl_page",
        side_effect=fake_crawl_page
    ):

        result = crawl_website(
            "https://example.com/",
            max_pages=20,
            max_depth=2
        )

    print("=== Crawl Summary ===")
    print(f"Pages crawled: {len(result['pages'])}")
    print(f"Failed pages: {len(result['failed_pages'])}")

    print("\n=== URLs Fetched ===")

    for url in calls:
        print(url)

    print("\n=== Duplicate Check ===")
    print(f"Total requests: {len(calls)}")
    print(f"Unique requests: {len(set(calls))}")
    print(f"No duplicates: {len(calls) == len(set(calls))}")






