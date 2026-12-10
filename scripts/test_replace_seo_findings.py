
from app.db.session import SessionLocal
from app.db.models import CrawlJob, CrawledPage, SEOFinding
from app.db.crud.seo_findings import (
    create_seo_findings,
    replace_seo_findings,
    get_seo_findings,
    delete_seo_findings,
)


def run_tests():
    db = SessionLocal()

    try:
        job = (
            db.query(CrawlJob)
            .filter(CrawlJob.status == "completed")
            .order_by(CrawlJob.id.desc())
            .first()
        )

        assert job is not None, "No completed crawl job found"

        page = (
            db.query(CrawledPage)
            .filter(CrawledPage.job_id == job.id)
            .first()
        )

        assert page is not None, "No crawled page found"

        print(f"\nUsing Crawl Job ID: {job.id}")

        # Clean existing findings for this test job
        delete_seo_findings(db, job.id)

        # --------------------------------
        # TEST 1: Insert initial findings
        # --------------------------------

        initial_findings = [
            {
                "rule_id": "SEO-001",
                "name": "Missing page title",
                "severity": "high",
                "scope": "page",
                "description": "Initial test finding.",
                "page_url": page.url,
                "evidence": {"field": "title"},
                "recommendation": "Add a title."
            },
            {
                "rule_id": "SEO-003",
                "name": "Duplicate page titles",
                "severity": "high",
                "scope": "website",
                "description": "Initial website finding.",
                "page_url": None,
                "evidence": {"affected_pages_count": 2},
                "recommendation": "Use unique titles."
            }
        ]

        initial_records = create_seo_findings(
            db, job.id, initial_findings
        )

        assert len(initial_records) == 2

        old_ids = {record.id for record in initial_records}

        print("TEST 1: Initial findings inserted successfully")

        # --------------------------------
        # TEST 2: Replace findings
        # --------------------------------

        new_findings = [
            {
                "rule_id": "SEO-007",
                "name": "Images missing alt attributes",
                "severity": "low",
                "scope": "page",
                "description": "New test finding.",
                "page_url": page.url,
                "evidence": {"images_missing_alt": 2},
                "recommendation": "Add image alt attributes."
            }
        ]

        new_records = replace_seo_findings(
            db, job.id, new_findings
        )

        assert len(new_records) == 1
        assert new_records[0].rule_id == "SEO-007"
        assert new_records[0].page_id == page.id

        current_records = get_seo_findings(db, job.id)

        assert len(current_records) == 1
        assert current_records[0].id == new_records[0].id
        assert current_records[0].id not in old_ids

        print("TEST 2: Old findings replaced successfully")

        # --------------------------------
        # TEST 3: Replace with empty list
        # --------------------------------

        empty_records = replace_seo_findings(
            db, job.id, []
        )

        assert empty_records == []
        assert get_seo_findings(db, job.id) == []

        print("TEST 3: Empty replacement deleted old findings")

        # --------------------------------
        # TEST 4: Rollback after failure
        # --------------------------------

        create_seo_findings(
            db, job.id, initial_findings
        )

        before_failure = get_seo_findings(db, job.id)

        before_ids = {record.id for record in before_failure}

        invalid_findings = [
            {
                "rule_id": "SEO-001",
                "name": "Invalid page finding",
                "severity": "high",
                "scope": "page",
                "description": "This should fail.",
                "page_url": "https://invalid-test-url.example/",
                "evidence": {},
                "recommendation": "Test rollback."
            }
        ]

        try:
            replace_seo_findings(
                db, job.id, invalid_findings
            )
            assert False, "Expected ValueError was not raised"

        except ValueError as error:
            assert "Could not find crawled page" in str(error)

        after_failure = get_seo_findings(db, job.id)

        after_ids = {record.id for record in after_failure}

        assert after_ids == before_ids

        print("TEST 4: Previous findings restored after failure")

        print("\nALL REPLACEMENT TESTS PASSED!")

    finally:
        # Clean up only the test job's SEO findings
        if job is not None:
            delete_seo_findings(db, job.id)

        db.close()


if __name__ == "__main__":
    run_tests()
