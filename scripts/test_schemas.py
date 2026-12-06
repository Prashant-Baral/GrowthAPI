from datetime import datetime, timezone
from pydantic import ValidationError

from app.schemas.crawls import (
    CrawlRequest,
    CrawlJobResponse,
)


# TEST 1: Valid request

valid_request = CrawlRequest(
    url="https://example.com",
    max_pages=10,
    max_depth=2,
)

print("Valid request:")
print(valid_request.model_dump())


# TEST 2: Invalid request

try:
    invalid_request = CrawlRequest(
        url="https://example.com",
        max_pages=500,
        max_depth=2,
    )
except ValidationError as e:
    print("\nInvalid request rejected:")
    print(e)


# TEST 3: SQLAlchemy object conversion

from app.db.models import CrawlJob

sample_job = CrawlJob(
    id=100,
    start_url="https://example.com",
    status="completed",
    max_pages=10,
    max_depth=2,
    total_pages_crawled=8,
    total_pages_failed=2,
    started_at=datetime.now(timezone.utc),
)

job_response = CrawlJobResponse.model_validate(sample_job)

print("\nSQLAlchemy object converted:")
print(job_response.model_dump())

