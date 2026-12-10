
from app.db.session import SessionLocal
from app.db.models import CrawlJob, CrawledPage, SEOFinding
from app.db.crud.seo_findings import create_seo_findings


def run_tests():
    db = SessionLocal()
    created_ids = []

    try:
        # Find an existing completed crawl job
        job = (
            db.query(CrawlJob)
            .filter(CrawlJob.status == "completed")
            .order_by(CrawlJob.id.desc())
            .first()
        )

        assert job is not None, "No completed crawl job found"

        # Fetch one successfully crawled page
        page = (
            db.query(CrawledPage)
            .filter(CrawledPage.job_id == job.id)
            .first()
        )

        assert page is not None, "No crawled page found for this job"

        print(f"\nUsing Crawl Job ID: {job.id}")
        print(f"Using Page URL: {page.url}")

        # --------------------------------
        # TEST 1: Page-level finding
        # --------------------------------

        page_finding = {
            "rule_id": "SEO-001",
            "name": "Missing page title",
            "severity": "high",
            "scope": "page",
            "description": "The page is missing a title.",
            "page_url": page.url,
            "evidence": {
                "field": "title",
                "observed_value": None
            },
            "recommendation": "Add a descriptive page title."
        }

        records = create_seo_findings(
            db, job.id, [page_finding]
        )

        created_ids.extend(record.id for record in records)

        assert len(records) == 1
        assert records[0].page_id == page.id
        assert records[0].job_id == job.id

        print("TEST 1: Page-level finding saved successfully")

        # --------------------------------
        # TEST 2: Website-level finding
        # --------------------------------

        website_finding = {
            "rule_id": "SEO-003",
            "name": "Duplicate page titles",
            "severity": "high",
            "scope": "website",
            "description": "Multiple pages have duplicate titles.",
            "page_url": None,
            "evidence": {
                "affected_pages_count": 2,
                "affected_urls": [
                    page.url,
                    "https://example.com/another-page"
                ]
            },
            "recommendation": "Use unique titles for each page."
        }

        records = create_seo_findings(
            db, job.id, [website_finding]
        )

        created_ids.extend(record.id for record in records)

        assert len(records) == 1
        assert records[0].page_id is None
        assert records[0].job_id == job.id

        print("TEST 2: Website-level finding saved with NULL page_id")

        # --------------------------------
        # TEST 3: Empty findings
        # --------------------------------

        records = create_seo_findings(db, job.id, [])

        assert records == []

        print("TEST 3: Empty findings handled correctly")

        # --------------------------------
        # TEST 4: Invalid page URL
        # --------------------------------

        invalid_finding = {
            "rule_id": "SEO-001",
            "name": "Missing page title",
            "severity": "high",
            "scope": "page",
            "description": "Test invalid page reference.",
            "page_url": "https://invalid-test-url.example/",
            "evidence": {},
            "recommendation": "Test recommendation."
        }

        try:
            create_seo_findings(
                db, job.id, [invalid_finding]
            )
            assert False, "Expected ValueError was not raised"

        except ValueError as error:
            assert "Could not find crawled page" in str(error)

        print("TEST 4: Invalid page URL rejected correctly")

        # --------------------------------
        # TEST 5: Verify database records
        # --------------------------------

        saved_records = (
            db.query(SEOFinding)
            .filter(SEOFinding.id.in_(created_ids))
            .all()
        )

        assert len(saved_records) == 2

        page_record = next(
            record for record in saved_records
            if record.scope == "page"
        )

        website_record = next(
            record for record in saved_records
            if record.scope == "website"
        )

        assert page_record.page_id == page.id
        assert website_record.page_id is None

        print("TEST 5: Database records verified successfully")

        print("\nALL SEO FINDINGS CRUD TESTS PASSED!")

    finally:
        # Remove only records created by this test
        if created_ids:
            db.query(SEOFinding).filter(
                SEOFinding.id.in_(created_ids)
            ).delete(synchronize_session=False)

            db.commit()

        db.close()


if __name__ == "__main__":
    run_tests()
