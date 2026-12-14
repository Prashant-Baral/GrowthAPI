from app.db.crud.crawls import create_crawl_job, create_crawled_pages
from app.db.crud.seo_findings import (
    count_seo_findings,
    create_seo_findings,
    delete_seo_findings,
    get_seo_findings,
    replace_seo_findings,
)


def create_test_pages(db_session, job_id):
    pages = [
        {
            "url": "https://example.com",
            "status_code": 200,
            "content_type": "text/html",
            "response_url": "https://example.com",
            "depth": 0,
            "title": "Example",
            "meta_description": None,
            "canonical_url": None,
            "robots": None,
            "headings": {},
            "links": {},
            "images": [],
            "statistics": {},
        },
        {
            "url": "https://example.com/about",
            "status_code": 200,
            "content_type": "text/html",
            "response_url": "https://example.com/about",
            "depth": 1,
            "title": "About",
            "meta_description": None,
            "canonical_url": None,
            "robots": None,
            "headings": {},
            "links": {},
            "images": [],
            "statistics": {},
        },
    ]

    return create_crawled_pages(
        db=db_session,
        job_id=job_id,
        pages=pages,
    )


def test_create_and_get_seo_findings(db_session):
    job = create_crawl_job(
        db=db_session,
        start_url="https://example.com",
        max_pages=10,
        max_depth=2,
    )

    pages = create_test_pages(db_session, job.id)

    findings = [
        {
            "rule_id": "META_DESC_MISSING",
            "name": "Missing meta description",
            "severity": "warning",
            "scope": "page",
            "page_url": "https://example.com/about",
            "description": "The page has no meta description.",
            "evidence": {"meta_description": None},
            "recommendation": "Add a meaningful meta description.",
        },
        {
            "rule_id": "SITE_ISSUE",
            "name": "Site-level issue",
            "severity": "critical",
            "scope": "site",
            "description": "A site-wide issue was detected.",
            "evidence": {"issue": "example"},
            "recommendation": "Investigate and resolve the issue.",
        },
    ]

    created_findings = create_seo_findings(
        db=db_session,
        job_id=job.id,
        findings=findings,
    )

    assert len(created_findings) == 2

    page_finding = created_findings[0]
    site_finding = created_findings[1]

    assert page_finding.id is not None
    assert page_finding.job_id == job.id
    assert page_finding.page_id == pages[1].id
    assert page_finding.rule_id == findings[0]["rule_id"]
    assert page_finding.evidence == findings[0]["evidence"]

    assert site_finding.id is not None
    assert site_finding.job_id == job.id
    assert site_finding.page_id is None
    assert site_finding.scope == "site"

    retrieved_findings = get_seo_findings(
        db=db_session,
        job_id=job.id,
    )

    assert len(retrieved_findings) == 2
    assert retrieved_findings[0].id == page_finding.id
    assert retrieved_findings[1].id == site_finding.id


def test_get_seo_findings_pagination(db_session):
    job = create_crawl_job(
        db=db_session,
        start_url="https://example.com",
        max_pages=10,
        max_depth=2,
    )

    findings = [
        {
            "rule_id": f"RULE_{number}",
            "name": f"Finding {number}",
            "severity": "warning",
            "scope": "site",
            "description": f"Description {number}",
            "evidence": {"number": number},
            "recommendation": f"Recommendation {number}",
        }
        for number in range(1, 4)
    ]

    created_findings = create_seo_findings(
        db=db_session,
        job_id=job.id,
        findings=findings,
    )

    retrieved_findings = get_seo_findings(
        db=db_session,
        job_id=job.id,
        skip=1,
        limit=1,
    )

    assert len(retrieved_findings) == 1
    assert retrieved_findings[0].id == created_findings[1].id


def test_count_seo_findings(db_session):
    job = create_crawl_job(
        db=db_session,
        start_url="https://example.com",
        max_pages=10,
        max_depth=2,
    )

    findings = [
        {
            "rule_id": f"RULE_{number}",
            "name": f"Finding {number}",
            "severity": "warning",
            "scope": "site",
            "description": f"Description {number}",
            "evidence": {"number": number},
            "recommendation": f"Recommendation {number}",
        }
        for number in range(1, 4)
    ]

    create_seo_findings(
        db=db_session,
        job_id=job.id,
        findings=findings,
    )

    assert count_seo_findings(db=db_session, job_id=job.id) == 3


def test_delete_seo_findings(db_session):
    job = create_crawl_job(
        db=db_session,
        start_url="https://example.com",
        max_pages=10,
        max_depth=2,
    )

    findings = [
        {
            "rule_id": f"RULE_{number}",
            "name": f"Finding {number}",
            "severity": "warning",
            "scope": "site",
            "description": f"Description {number}",
            "evidence": {"number": number},
            "recommendation": f"Recommendation {number}",
        }
        for number in range(1, 4)
    ]

    create_seo_findings(
        db=db_session,
        job_id=job.id,
        findings=findings,
    )

    deleted_count = delete_seo_findings(
        db=db_session,
        job_id=job.id,
    )

    assert deleted_count == 3
    assert count_seo_findings(db=db_session, job_id=job.id) == 0


def test_create_seo_findings_with_empty_input(db_session):
    job = create_crawl_job(
        db=db_session,
        start_url="https://example.com",
        max_pages=10,
        max_depth=2,
    )

    result = create_seo_findings(
        db=db_session,
        job_id=job.id,
        findings=[],
    )

    assert result == []
    assert count_seo_findings(db=db_session, job_id=job.id) == 0


def test_create_seo_finding_with_missing_page(db_session):
    job = create_crawl_job(
        db=db_session,
        start_url="https://example.com",
        max_pages=10,
        max_depth=2,
    )

    finding = {
        "rule_id": "META_DESC_MISSING",
        "name": "Missing meta description",
        "severity": "warning",
        "scope": "page",
        "page_url": "https://example.com/nonexistent",
        "description": "The page has no meta description.",
        "evidence": {"meta_description": None},
        "recommendation": "Add a meaningful meta description.",
    }

    import pytest

    with pytest.raises(ValueError, match="Could not find crawled page"):
        create_seo_findings(
            db=db_session,
            job_id=job.id,
            findings=[finding],
        )

    assert count_seo_findings(db=db_session, job_id=job.id) == 0



def test_replace_seo_findings(db_session):
    job = create_crawl_job(
        db=db_session,
        start_url="https://example.com",
        max_pages=10,
        max_depth=2,
    )

    create_test_pages(db_session, job.id)

    original_finding = {
        "rule_id": "OLD_RULE",
        "name": "Original finding",
        "severity": "warning",
        "scope": "site",
        "description": "Original description.",
        "evidence": {"old": True},
        "recommendation": "Original recommendation.",
    }

    replacement_finding = {
        "rule_id": "NEW_RULE",
        "name": "Replacement finding",
        "severity": "critical",
        "scope": "page",
        "page_url": "https://example.com/about",
        "description": "Replacement description.",
        "evidence": {"new": True},
        "recommendation": "Replacement recommendation.",
    }

    create_seo_findings(
        db=db_session,
        job_id=job.id,
        findings=[original_finding],
    )

    replaced = replace_seo_findings(
        db=db_session,
        job_id=job.id,
        findings=[replacement_finding],
    )

    assert len(replaced) == 1
    assert replaced[0].rule_id == "NEW_RULE"
    assert replaced[0].page_id is not None

    retrieved = get_seo_findings(
        db=db_session,
        job_id=job.id,
    )

    assert len(retrieved) == 1
    assert retrieved[0].rule_id == "NEW_RULE"


def test_replace_seo_findings_with_empty_input(db_session):
    job = create_crawl_job(
        db=db_session,
        start_url="https://example.com",
        max_pages=10,
        max_depth=2,
    )

    create_seo_findings(
        db=db_session,
        job_id=job.id,
        findings=[
            {
                "rule_id": "OLD_RULE",
                "name": "Original finding",
                "severity": "warning",
                "scope": "site",
                "description": "Original description.",
                "evidence": {"old": True},
                "recommendation": "Original recommendation.",
            }
        ],
    )

    replaced = replace_seo_findings(
        db=db_session,
        job_id=job.id,
        findings=[],
    )

    assert replaced == []
    assert count_seo_findings(db=db_session, job_id=job.id) == 0


def test_replace_seo_findings_rolls_back_on_invalid_page(db_session):
    import pytest

    job = create_crawl_job(
        db=db_session,
        start_url="https://example.com",
        max_pages=10,
        max_depth=2,
    )

    create_test_pages(db_session, job.id)

    original_finding = {
        "rule_id": "OLD_RULE",
        "name": "Original finding",
        "severity": "warning",
        "scope": "site",
        "description": "Original description.",
        "evidence": {"old": True},
        "recommendation": "Original recommendation.",
    }

    invalid_finding = {
        "rule_id": "INVALID_RULE",
        "name": "Invalid finding",
        "severity": "warning",
        "scope": "page",
        "page_url": "https://example.com/nonexistent",
        "description": "Invalid page reference.",
        "evidence": {},
        "recommendation": "Fix the page reference.",
    }

    create_seo_findings(
        db=db_session,
        job_id=job.id,
        findings=[original_finding],
    )

    with pytest.raises(ValueError, match="Could not find crawled page"):
        replace_seo_findings(
            db=db_session,
            job_id=job.id,
            findings=[invalid_finding],
        )

    retrieved = get_seo_findings(
        db=db_session,
        job_id=job.id,
    )

    assert len(retrieved) == 1
    assert retrieved[0].rule_id == "OLD_RULE"
    assert retrieved[0].name == "Original finding"
