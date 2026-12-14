from app.db.crud.crawls import (
    create_crawl_job,
    create_crawled_errors,
    get_crawled_errors,
)


def test_create_and_get_crawled_errors(db_session):
    job = create_crawl_job(
        db=db_session,
        start_url="https://example.com",
        max_pages=10,
        max_depth=2,
    )

    failed_pages = [
        {
            "url": "https://example.com/about",
            "error": "Connection timed out",
        },
        {
            "url": "https://example.com/contact",
            "error": "HTTP status error: 404",
        },
    ]

    created_errors = create_crawled_errors(
        db=db_session,
        job_id=job.id,
        failed_pages=failed_pages,
    )

    assert len(created_errors) == 2

    for error in created_errors:
        assert error.id is not None
        assert error.job_id == job.id
        assert error.created_at is not None

    retrieved_errors = get_crawled_errors(
        db=db_session,
        job_id=job.id,
    )

    assert len(retrieved_errors) == 2
    assert retrieved_errors[0].url == failed_pages[0]["url"]
    assert retrieved_errors[0].error_message == failed_pages[0]["error"]
    assert retrieved_errors[1].url == failed_pages[1]["url"]
    assert retrieved_errors[1].error_message == failed_pages[1]["error"]


def test_get_crawled_errors_pagination(db_session):
    job = create_crawl_job(
        db=db_session,
        start_url="https://example.org",
        max_pages=10,
        max_depth=2,
    )

    failed_pages = [
        {
            "url": "https://example.org/page-1",
            "error": "Timeout",
        },
        {
            "url": "https://example.org/page-2",
            "error": "404 Not Found",
        },
        {
            "url": "https://example.org/page-3",
            "error": "Connection refused",
        },
    ]

    create_crawled_errors(
        db=db_session,
        job_id=job.id,
        failed_pages=failed_pages,
    )

    retrieved_errors = get_crawled_errors(
        db=db_session,
        job_id=job.id,
        skip=1,
        limit=1,
    )

    assert len(retrieved_errors) == 1
    assert retrieved_errors[0].url == failed_pages[1]["url"]
    assert retrieved_errors[0].error_message == failed_pages[1]["error"]


def test_create_crawled_errors_with_empty_input(db_session):
    job = create_crawl_job(
        db=db_session,
        start_url="https://example.com",
        max_pages=10,
        max_depth=2,
    )

    existing_error = {
        "url": "https://example.com/about",
        "error": "Connection timed out",
    }

    create_crawled_errors(
        db=db_session,
        job_id=job.id,
        failed_pages=[existing_error],
    )

    result = create_crawled_errors(
        db=db_session,
        job_id=job.id,
        failed_pages=[],
    )

    assert result == []

    retrieved_errors = get_crawled_errors(
        db=db_session,
        job_id=job.id,
    )

    assert len(retrieved_errors) == 1
    assert retrieved_errors[0].url == existing_error["url"]
    assert retrieved_errors[0].error_message == existing_error["error"]
