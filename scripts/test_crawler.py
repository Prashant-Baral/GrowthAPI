from pprint import pprint
from app.services.crawler import crawl_page, normalise_url, is_internal_url, crawl_website

if __name__ == "__main__":
    website = "https://books.toscrape.com/"
    result = crawl_website(website, max_pages=9, max_depth=3)
    
    print(website)
    print("=== Crawl Summary ===")
    print(f"Pages crawled: {len(result['pages'])}")
    print(f"Failed pages: {len(result['failed_pages'])}")

    print("\n=== Crawled Pages ===")
    for page in result["pages"]:
        print(f"- {page['title']} ({page['url']})")

    print("\n=== Failed Pages ===")
    for failed in result["failed_pages"]:
        print(f"- {failed['url']}: {failed['error']}")

