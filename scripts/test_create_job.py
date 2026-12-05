from app.db.models import CrawlJob
from app.db.session import SessionLocal
from app.db.crud.crawls import create_crawl_job
db = SessionLocal()
try:
    job = create_crawl_job(
	db=db,
        start_url="https://books.toscrape.com",
        max_pages=20,
        max_depth=2,
    )

    print("Created CrawlJob:")
    print(f"  id: {job.id}")
    print(f"  start_url: {job.start_url}")
    print(f"  status: {job.status}")
    print(f"  max_pages: {job.max_pages}")
    print(f"  max_depth: {job.max_depth}")
    print(f"  total_pages_crawled: {job.total_pages_crawled}")
    print(f"  total_pages_failed: {job.total_pages_failed}")
    print(f"  started_at: {job.started_at}")
    print(f"  completed_at: {job.completed_at}")
finally:
    db.close()

