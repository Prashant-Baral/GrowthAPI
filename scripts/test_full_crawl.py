
from app.db.session import SessionLocal
from app.db.crud.crawls import (
    create_crawl_job,
    start_crawl_job,
    create_crawled_pages,
    create_crawled_errors,
    complete_crawl_job,
)
from app.services.crawler import crawl_website


db = SessionLocal()

try:
    # 1. Create a new crawl job
    job = create_crawl_job(
        db=db,
        start_url="https://books.toscrape.com",
        max_pages=5,
        max_depth=1,
    )

    print(f"Job created: {job.id}")
    print(f"Initial status: {job.status}")

    # 2. Mark the job as running
    job = start_crawl_job(
        db=db,
        job_id=job.id,
    )

    print(f"Current status: {job.status}")

    # 3. Execute the crawler
    result = crawl_website(
        start_url=job.start_url,
        max_pages=job.max_pages,
        max_depth=job.max_depth,
    )

    print(f"Pages crawled: {result['total_pages_crawled']}")
    print(f"Pages failed: {result['total_pages_failed']}")

    # 4. Save successfully crawled pages
    saved_pages = create_crawled_pages(
        db=db,
        job_id=job.id,
        pages=result["pages"],
    )

    print(f"Pages saved: {len(saved_pages)}")

    # 5. Save failed requests
    saved_errors = create_crawled_errors(
        db=db,
        job_id=job.id,
        failed_pages=result["failed_pages"],
    )

    print(f"Errors saved: {len(saved_errors)}")

    # 6. Mark the job as completed
    completed_job = complete_crawl_job(
        db=db,
        job_id=job.id,
        total_pages_crawled=result["total_pages_crawled"],
        total_pages_failed=result["total_pages_failed"],
    )

    print("\n========== FINAL RESULT ==========")
    print(f"Job ID: {completed_job.id}")
    print(f"Status: {completed_job.status}")
    print(f"Pages crawled: {completed_job.total_pages_crawled}")
    print(f"Pages failed: {completed_job.total_pages_failed}")
    print(f"Completed at: {completed_job.completed_at}")

finally:
    db.close()

