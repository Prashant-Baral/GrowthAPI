from datetime import datetime, timezone
from urllib.parse import urljoin, urlparse , urlsplit , urlunsplit
import time
import httpx
from bs4 import BeautifulSoup
from collections import deque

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
    total_headings = len(headings)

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
    
    #image
    images= []
    images_missing_alt = 0
    images_empty_alt = 0
    images_with_alt = 0
    for i in soup.find_all("img"):
        alt_text = i.get("alt")
        if(alt_text  is None):
            images_missing_alt += 1
        elif(alt_text.strip() == ""):
            images_empty_alt +=1
        else:
            images_with_alt +=1 
        
        src_to_combine = i.get("data-src") or i.get("src")

        resolved_src = urljoin(str(response.url), src_to_combine) if src_to_combine else None
        
        srcset =i.get("srcset")
        if srcset is not None:
           srcset = srcset.split(",")
       
        images.append({
           "src" : resolved_src,
           "alt" : alt_text.strip() if alt_text else "",
           "has_alt" : True if alt_text is not None else False,
           "srcset" : srcset,

        })
    total_images = len(images)
       
    return {
        "url": url,
        "title": title,
        "meta_description": meta_description,
        "headings": headings,
        "canonical_url":canonical_url,
        "robots": robots_content,
        "links" : links,
        "images" : images,
        "status_code": response.status_code,
        "content_type": content_type,
        "response_url": str(response.url),
        "statistics" : {
            "total_headings": total_headings,
            "total_links" : total_links,
            "internal_links" : internal_count,
            "external_links" : external_count,
            "total_images" : total_images,
            "images_missing_alt" : images_missing_alt ,
            "images_empty_alt" : images_empty_alt,
            "images_with_alt" : images_with_alt,
            "response_time": response_time,
            "crawled_at" : datetime.now(timezone.utc).isoformat()
        }
    }



def normalise_url(url : str )-> str :

    parts = urlsplit(url)

    parts = parts._replace(
        scheme = parts.scheme.lower(),
        netloc = parts.netloc.lower(),
	fragment = ""
    )
    
    if parts.scheme == "http" and parts.netloc.endswith(":80"):
        parts = parts._replace(netloc = parts.netloc[:-3])
    elif parts.scheme == "https" and parts.netloc.endswith(":443"):
        parts = parts._replace(netloc = parts.netloc[:-4])

    if not parts.path:
       parts= parts._replace(path = "/")

    normalized_url = urlunsplit(parts)
    return normalized_url


def is_internal_url(url : str , base_url : str) -> bool :
    return urlparse(base_url).hostname.lower()  ==  urlparse(url).hostname.lower()


def crawl_website(start_url: str , max_pages: int = 20 , max_depth: int = 2) -> dict :
   
    start_url = normalise_url(start_url)
    queue = deque([(start_url,0)])
    visited = set()
    pages = []
    failed_pages = []

    while queue:
        next_url = queue.popleft()
        current_url , current_depth = next_url
        current_url = normalise_url(current_url)
        
        if not current_url or current_url in visited:
            continue
        if not is_internal_url(current_url, start_url):
            continue

        if(len(visited) >= max_pages):
            break
        
        visited.add(current_url)
         
        try :
            page_data =  crawl_page(current_url)
            page_data["depth"] = current_depth
            pages.append(page_data)
        except Exception as e:
            failed_pages.append({"url": current_url,"error":str(e) })	
            continue 

        if current_depth < max_depth:
            for link in page_data["links"]:
                raw_url = link["url"]
                normalised_url = normalise_url(raw_url)
                if normalised_url and is_internal_url(normalised_url,start_url) == True and normalised_url not in visited:
                    queue.append((normalised_url,current_depth+1))

    return {
        "start_url" : start_url ,
        "total_pages_crawled" : len(pages),
        "total_pages_failed" : len(failed_pages),
        "pages" : pages, 
        "failed_pages" : failed_pages,            
    }
        
        
            
