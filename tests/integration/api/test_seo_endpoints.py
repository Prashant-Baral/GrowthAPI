
import pytest

from app.db.crud.crawls import (
    complete_crawl_job,
    create_crawl_job,
    create_crawled_pages,
)
from app.db.models import SEOFinding


def make_page(url: str) -> dict:
    return {
        "url": url,
        "status_code": 200,
        "content_type": "text/html",
        "response_url": url,
        "depth": 0,
        "title": "Shared title for testing",
        "meta_description": "Shared description for testing duplicate metadata detection.",
        "canonical_url": None,
        "robots": "",
        "headings": [],
        "links": [],
        "images": [],
        "statistics": {},
    }


def create_completed_job(db_session, pages=None):
    job = create_crawl_job(
        db_session,
        start_url="https://example.com",
        max_pages=10,
        max_depth=2,
    )

    create_crawled_pages(
        db_session,
        job.id,
        pages or [],
    )

    complete_crawl_job(
        db_session,
        job.id,
        total_pages_crawled=len(pages or []),
        total_pages_failed=0,
    )

    return job


def test_analyze_completed_crawl_persists_findings(client, db_session):
    pages = [
        make_page("https://example.com/"),
        make_page("https://example.com/about"),
    ]
    job = create_completed_job(db_session, pages)

    response = client.post(f"/api/crawls/{job.id}/analyze")

    assert response.status_code == 200

    findings = response.json()

    assert len(findings) > 0

    rule_ids = {finding["rule_id"] for finding in findings}

    assert "SEO-005" in rule_ids
    assert "SEO-009" in rule_ids
    assert "SEO-003" in rule_ids
    assert "SEO-004" in rule_ids

    page_findings = [
        finding for finding in findings
        if finding["scope"] == "page"
    ]
    site_findings = [
        finding for finding in findings
        if finding["scope"] == "website"
    ]

    assert page_findings
    assert site_findings
    assert all(finding["page_id"] is not None for finding in page_findings)
    assert all(finding["page_id"] is None for finding in site_findings)

    stored_count = (
        db_session.query(SEOFinding)
        .filter(SEOFinding.job_id == job.id)
        .count()
    )

    assert stored_count == len(findings)


def test_analyze_nonexistent_job_returns_404(client):
    response = client.post("/api/crawls/999999/analyze")

    assert response.status_code == 404


def test_analyze_incomplete_crawl_returns_409(client, db_session):
    job = create_crawl_job(
        db_session,
        start_url="https://example.com",
        max_pages=10,
        max_depth=2,
    )

    response = client.post(f"/api/crawls/{job.id}/analyze")

    assert response.status_code == 409
    assert "must be completed" in response.json()["detail"]


def test_get_findings_empty(client, db_session):
    job = create_completed_job(db_session)

    response = client.get(f"/api/crawls/{job.id}/findings")

    assert response.status_code == 200
    assert response.json() == {
        "findings": [],
        "total": 0,
        "skip": 0,
        "limit": 10,
    }


def test_get_findings(client, db_session):
    job = create_completed_job(
        db_session,
        [make_page("https://example.com/")],
    )

    client.post(f"/api/crawls/{job.id}/analyze")

    response = client.get(f"/api/crawls/{job.id}/findings")

    assert response.status_code == 200

    data = response.json()

    assert data["total"] > 0
    assert len(data["findings"]) == data["total"]
    assert data["skip"] == 0
    assert data["limit"] == 10


def test_get_findings_pagination(client, db_session):
    job = create_completed_job(
        db_session,
        [make_page("https://example.com/")],
    )

    client.post(f"/api/crawls/{job.id}/analyze")

    first_response = client.get(
        f"/api/crawls/{job.id}/findings",
        params={"skip": 0, "limit": 2},
    )

    second_response = client.get(
        f"/api/crawls/{job.id}/findings",
        params={"skip": 2, "limit": 2},
    )

    assert first_response.status_code == 200
    assert second_response.status_code == 200

    first = first_response.json()
    second = second_response.json()

    assert first["total"] == second["total"]
    assert len(first["findings"]) == 2
    assert first["findings"][0]["id"] != second["findings"][0]["id"]
    assert first["skip"] == 0
    assert second["skip"] == 2


@pytest.mark.parametrize(
    ("skip", "limit"),
    [
        (-1, 10),
        (0, 0),
        (0, 101),
    ],
)
def test_get_findings_rejects_invalid_pagination(
    client,
    db_session,
    skip,
    limit,
):
    job = create_completed_job(db_session)

    response = client.get(
        f"/api/crawls/{job.id}/findings",
        params={"skip": skip, "limit": limit},
    )

    assert response.status_code == 422


def test_get_findings_nonexistent_job_returns_404(client):
    response = client.get("/api/crawls/999999/findings")

    assert response.status_code == 404


def test_reanalysis_replaces_existing_findings(client, db_session):
    job = create_completed_job(
        db_session,
        [
            make_page("https://example.com/"),
            make_page("https://example.com/about"),
        ],
    )

    first_response = client.post(f"/api/crawls/{job.id}/analyze")

    assert first_response.status_code == 200

    first_count = (
        db_session.query(SEOFinding)
        .filter(SEOFinding.job_id == job.id)
        .count()
    )

    second_response = client.post(f"/api/crawls/{job.id}/analyze")

    assert second_response.status_code == 200

    second_count = (
        db_session.query(SEOFinding)
        .filter(SEOFinding.job_id == job.id)
        .count()
    )

    assert first_count == second_count
    assert len(second_response.json()) == second_count
