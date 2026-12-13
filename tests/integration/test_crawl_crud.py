from app.db.crud.crawls import create_crawl_job, get_crawl_job


def test_create_and_get_crawl_job(db_session):

    start_url = "https://example.com"
    max_pages = 10
    max_depth = 2

    created_job = create_crawl_job(
        db=db_session, start_url=start_url, max_pages=max_pages, max_depth=max_depth
    )

    assert created_job.id is not None

    retrieved_job = get_crawl_job(
        db=db_session,
        job_id=created_job.id,
    )

    assert retrieved_job is not None
    assert retrieved_job.id == created_job.id
    assert retrieved_job.start_url == start_url
    assert retrieved_job.max_pages == max_pages
    assert retrieved_job.max_depth == max_depth
    assert retrieved_job.status == "pending"


def test_get_nonexistent_job(db_session):

    retrieved = get_crawl_job(db=db_session, job_id=999999)
    assert retrieved is None
