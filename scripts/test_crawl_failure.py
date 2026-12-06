
from fastapi.testclient import TestClient

from app.main import app
import app.routes.crawls as crawls_route

from app.db.session import SessionLocal
from app.db.models import CrawlJob


def simulated_crawler_failure(*args, **kwargs):
    raise RuntimeError("Simulated crawler failure")


# Temporarily replace the real crawler function.
original_crawler = crawls_route.crawl_website
crawls_route.crawl_website = simulated_crawler_failure

try:
    with TestClient(app, raise_server_exceptions=False) as client:
        response = client.post(
            "/api/crawls",
            json={
                "url": "https://example.com/",
                "max_pages": 5,
                "max_depth": 2
            }
        )

    print("HTTP status:", response.status_code)
    print("API response:", response.text)
    print("Content-Type:", response.headers.get("content-type"))
finally:
    # Restore the original crawler function.
    crawls_route.crawl_website = original_crawler


# Verify the job directly in PostgreSQL.
with SessionLocal() as db:
    job = (
        db.query(CrawlJob)
        .order_by(CrawlJob.id.desc())
        .first()
    )

    print("\nDatabase verification:")
    print("Job ID:", job.id)
    print("Status:", job.status)
    print("Pages crawled:", job.total_pages_crawled)
    print("Pages failed:", job.total_pages_failed)
    print("Completed at:", job.completed_at)

