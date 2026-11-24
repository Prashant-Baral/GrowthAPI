from urllib.parse import urljoin, urlparse
import time
import httpx
from bs4 import BeautifulSoup


def crawl_page(url: str) -> dict:
    start_time = time.perf_counter()
    response = httpx.get(
        url,
        timeout=10,
        follow_redirects=True
    )
    end_time = time.perf_counter()
    response.raise_for_status()
    response_time = round((end_time - start_time) * 1000)
    
    content_type = response.headers.get("content-type", "")
    if "text/html" not in content_type.lower():
        raise ValueError("Only HTML pages are supported")

    soup = BeautifulSoup(response.text, "lxml")

    title_tag = soup.find("title")
    title = (
        title_tag.get_text(strip=True)
        if title_tag
        else None
    )

    description_tag = soup.find("meta", attrs={"name": "description"})
    meta_description = (
        description_tag.get("content")
        if description_tag
        else None
    )

    headings = []
    for h in soup.find_all(["h1", "h2", "h3", "h4", "h5", "h6"]):
        headings.append({
            "tag": h.name,
            "text": " ".join(h.get_text().split())
        })

    canonical_tag = soup.find("link",attrs = ({"rel":"canonical"}))
    href = canonical_tag.get("href") if canonical_tag else None
    canonical_url = urljoin(str(response.url),href) if href else None
    
    robots_tag = soup.find("meta", attrs = ({"name":"robots"}))
    robots_content = robots_tag.get("content", "") if robots_tag else ""

    page_domain = urlparse(str(response.url)).hostname
    links = []
    for l in soup.find_all("a",href = True):
        resolved_url  = urljoin(str(response.url), l.get("href"))
        link_domain = urlparse(resolved_url).hostname
        link_type = "internal"  if link_domain == page_domain else "external"
        links.append({
            "url" : resolved_url,
            "text" : " ".join(l.get_text().split()),
            "type" : link_type
        })
   
    total_links = len(links)
    internal_count = 0
    external_count = 0
    for i in links:
        if i["type"] == "internal":
            internal_count +=1
        else:
            external_count +=1        

    return {
        "url": url,
        "title": title,
        "meta_description": meta_description,
        "headings": headings,
        "canonical_url":canonical_url,
        "robots": robots_content,
        "links" : links,
        "response_time": response_time,
        "status_code": response.status_code,
        "content_type": content_type,
        "response_url": str(response.url),
        "response_text": response.text[:200],
        "total_links" : total_links,
        "internal links" : internal_count,
        "external_links" : external_count,
    }


