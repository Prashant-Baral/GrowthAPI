
from app.db.session import SessionLocal
from app.db.crud.crawls import get_crawl_job
from app.db.crud.seo_findings import get_seo_findings
from app.db.models import CrawlJob, SEOFinding
from app.services.seo.analysis_service import analyze_crawl_job


db = SessionLocal()

try:
    # Find a completed crawl job
    job = (
        db.query(CrawlJob)
        .filter(CrawlJob.status == "completed")
        .order_by(CrawlJob.id.desc())
        .first()
    )

    if job is None:
        raise RuntimeError("No completed crawl job found. Run a crawl first.")

    job_id = job.id

    print(f"Using Crawl Job ID: {job_id}")
    print(f"Website: {job.start_url}")

    # TEST 1: Analyze a completed crawl job
    findings = analyze_crawl_job(db, job_id)

    stored_findings = get_seo_findings(
        db, job_id, skip=0, limit=job.max_pages * 11 + 100
    )

    assert len(findings) == len(stored_findings)
    print(f"TEST 1: Analysis successful — {len(findings)} findings saved")

    # TEST 2: Re-analysis replaces previous findings
    first_ids = {finding.id for finding in findings}

    second_findings = analyze_crawl_job(db, job_id)

    second_ids = {finding.id for finding in second_findings}

    assert len(second_findings) == len(findings)
    assert first_ids.isdisjoint(second_ids)

    print("TEST 2: Re-analysis replaced previous findings successfully")

    # TEST 3: Nonexistent job
    try:
        analyze_crawl_job(db, -999999)
        raise AssertionError("Expected LookupError was not raised")
    except LookupError:
        print("TEST 3: Nonexistent job rejected correctly")

    # TEST 4: Job that is not completed
    temporary_job = CrawlJob(
        start_url="https://example.invalid/",
        status="running",
        max_pages=1,
        max_depth=0,
    )

    db.add(temporary_job)
    db.commit()
    db.refresh(temporary_job)

    temporary_job_id = temporary_job.id

    try:
        analyze_crawl_job(db, temporary_job_id)
        raise AssertionError("Expected ValueError was not raised")
    except ValueError:
        print("TEST 4: Running job rejected correctly")

    # Clean up temporary job
    db.delete(temporary_job)
    db.commit()

    # TEST 5: Empty completed job
    empty_job = CrawlJob(
        start_url="https://example.invalid/",
        status="completed",
        max_pages=1,
        max_depth=0,
    )

    db.add(empty_job)
    db.commit()
    db.refresh(empty_job)

    empty_job_id = empty_job.id

    empty_findings = analyze_crawl_job(db, empty_job_id)

    assert empty_findings == []

    remaining = get_seo_findings(
        db, empty_job_id, skip=0, limit=100
    )

    assert remaining == []

    print("TEST 5: Completed job with no pages handled correctly")

    # Clean up empty job
    db.delete(empty_job)
    db.commit()

    print("\nALL SEO ANALYSIS SERVICE TESTS PASSED!")

finally:
    db.close()
