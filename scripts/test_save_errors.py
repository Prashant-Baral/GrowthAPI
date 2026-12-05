from app.db.session import SessionLocal
from app.db.crud.crawls import create_crawled_errors

db = SessionLocal()

failed_pages = [
    {
        "url": "https://example.invalid/page1",
        "error": "Test connection failure"
    },
    {
        "url": "https://example.invalid/page2",
        "error": "Test timeout"
    }
]

try:
    saved_errors = create_crawled_errors(
        db=db,
        job_id=2,
        failed_pages=failed_pages
    )

    print(f"Errors saved: {len(saved_errors)}")

    for error in saved_errors:
        print(
            f"ID: {error.id} | "
            f"Job ID: {error.job_id} | "
            f"URL: {error.url}"
        )

finally:
    db.close()
