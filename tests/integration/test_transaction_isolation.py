import uuid

from sqlalchemy import select
from sqlalchemy.orm import sessionmaker

from app.db.crud.crawls import create_crawl_job
from app.db.models.crawls import CrawlJob


def test_transaction_isolation(test_engine):

    connection = test_engine.connect()
    outer_transaction = connection.begin()

    TestSessionLocal = sessionmaker(
        bind=connection,
        join_transaction_mode="create_savepoint",
        autoflush=False,
        expire_on_commit=False,
    )

    session = TestSessionLocal()
    unique_url = f"https://example.com/?test_id={uuid.uuid4().hex}"
    job_id = None
    try:
        job = create_crawl_job(
            db=session, start_url=unique_url, max_pages=5, max_depth=2
        )
        session.commit()

        job_id = job.id
        assert job_id is not None

        result = session.execute(
            select(CrawlJob.id).where(CrawlJob.id == job_id)
        ).scalar_one_or_none()
        assert result == job_id

    finally:
        session.close()

        if outer_transaction.is_active:
            outer_transaction.rollback()

        connection.close()

    with test_engine.connect() as verification_connection:
        result = verification_connection.execute(
            select(CrawlJob.id).where(CrawlJob.id == job_id)
        ).scalar_one_or_none()

    assert result is None
