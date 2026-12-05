from app.db.session import SessionLocal
from app.db.crud.crawls import complete_crawl_job

db = SessionLocal()

try:
    job = complete_crawl_job(
        db=db,
        job_id=2,
        total_pages_crawled=5,
        total_pages_failed=2
    )

    print(f"Job ID: {job.id}")
    print(f"Status: {job.status}")
    print(f"Pages crawled: {job.total_pages_crawled}")
    print(f"Pages failed: {job.total_pages_failed}")
    print(f"Completed at: {job.completed_at}")

finally:
    db.close()
