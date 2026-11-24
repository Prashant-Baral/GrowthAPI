from pprint import pprint

from app.services.crawler import crawl_page


if __name__ == "__main__":

    website = "https://quotes.toscrape.com/"

    result = crawl_page(website)

    pprint(result)


