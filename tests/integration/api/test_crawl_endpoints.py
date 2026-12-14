import pytest

from app.db.crud.crawls import (
    create_crawl_job,
    create_crawled_errors,
    create_crawled_pages,
    get_crawl_job,
)


def test_create_crawl_success(client, db_session, monkeypatch):
    def fake_crawl_website(start_url, max_pages, max_depth):
        assert start_url == "https://example.com/"
        assert max_pages == 5
        assert max_depth == 1

        return {
            "total_pages_crawled": 0,
            "total_pages_failed": 0,
            "pages": [],
            "failed_pages": [],
        }

    monkeypatch.setattr(
        "app.routes.crawls.crawl_website",
        fake_crawl_website,
    )

    response = client.post(
        "/api/crawls",
        json={
            "url": "https://example.com",
            "max_pages": 5,
            "max_depth": 1,
        },
    )

    assert response.status_code == 201

    data = response.json()

    assert data["job_id"] is not None
    assert data["status"] == "completed"
    assert data["total_pages_crawled"] == 0
    assert data["total_pages_failed"] == 0

    job = get_crawl_job(db=db_session, job_id=data["job_id"])

    assert job is not None
    assert job.status == "completed"
    assert job.start_url == "https://example.com/"
    assert job.max_pages == 5
    assert job.max_depth == 1


@pytest.mark.parametrize(
    "payload",
    [
        {
            "url": "not-a-valid-url",
            "max_pages": 5,
            "max_depth": 1,
        },
        {
            "url": "https://example.com",
            "max_pages": 0,
            "max_depth": 1,
        },
        {
            "url": "https://example.com",
            "max_pages": 101,
            "max_depth": 1,
        },
        {
            "url": "https://example.com",
            "max_pages": 5,
            "max_depth": -1,
        },
        {
            "url": "https://example.com",
            "max_pages": 5,
            "max_depth": 6,
        },
    ],
)
def test_create_crawl_rejects_invalid_request(client, payload):
    response = client.post("/api/crawls", json=payload)

    assert response.status_code == 422


def test_get_crawl_job(client, db_session):
    job = create_crawl_job(
        db=db_session,
        start_url="https://example.com",
        max_pages=5,
        max_depth=1,
    )

    response = client.get(f"/api/crawls/{job.id}")

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == job.id
    assert data["start_url"] == "https://example.com"
    assert data["status"] == "pending"
    assert data["max_pages"] == 5
    assert data["max_depth"] == 1


def test_get_nonexistent_crawl_job(client):
    response = client.get("/api/crawls/999999")

    assert response.status_code == 404


def make_page(url):
    return {
        "url": url,
        "status_code": 200,
        "content_type": "text/html",
        "response_url": url,
        "depth": 0,
        "title": f"Title for {url}",
        "meta_description": "Test description",
        "canonical_url": None,
        "robots": None,
        "headings": [],
        "links": [],
        "images": [],
        "statistics": {},
    }


def test_get_crawl_pages_empty(client, db_session):
    job = create_crawl_job(
        db=db_session,
        start_url="https://example.com",
        max_pages=5,
        max_depth=1,
    )

    response = client.get(f"/api/crawls/{job.id}/pages")

    assert response.status_code == 200
    assert response.json() == []


def test_get_crawl_pages(client, db_session):
    job = create_crawl_job(
        db=db_session,
        start_url="https://example.com",
        max_pages=5,
        max_depth=1,
    )

    pages = [
        make_page("https://example.com/one"),
        make_page("https://example.com/two"),
        make_page("https://example.com/three"),
    ]

    create_crawled_pages(db=db_session, job_id=job.id, pages=pages)

    response = client.get(f"/api/crawls/{job.id}/pages")

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 3
    assert data[0]["url"] == "https://example.com/one"
    assert data[1]["url"] == "https://example.com/two"
    assert data[2]["url"] == "https://example.com/three"
    assert data[0]["title"] == "Title for https://example.com/one"


def test_get_crawl_pages_pagination(client, db_session):
    job = create_crawl_job(
        db=db_session,
        start_url="https://example.com",
        max_pages=5,
        max_depth=1,
    )

    pages = [
        make_page("https://example.com/one"),
        make_page("https://example.com/two"),
        make_page("https://example.com/three"),
    ]

    create_crawled_pages(db=db_session, job_id=job.id, pages=pages)

    response = client.get(
        f"/api/crawls/{job.id}/pages?skip=1&limit=1"
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["url"] == "https://example.com/two"


def test_get_crawl_pages_rejects_invalid_pagination(client, db_session):
    job = create_crawl_job(
        db=db_session,
        start_url="https://example.com",
        max_pages=5,
        max_depth=1,
    )

    response = client.get(f"/api/crawls/{job.id}/pages?skip=-1")
    assert response.status_code == 422

    response = client.get(f"/api/crawls/{job.id}/pages?limit=0")
    assert response.status_code == 422

    response = client.get(f"/api/crawls/{job.id}/pages?limit=101")
    assert response.status_code == 422


def test_get_crawl_pages_nonexistent_job(client):
    response = client.get("/api/crawls/999999/pages")

    assert response.status_code == 404


def test_get_crawl_errors_empty(client, db_session):
    job = create_crawl_job(
        db=db_session,
        start_url="https://example.com",
        max_pages=5,
        max_depth=1,
    )

    response = client.get(f"/api/crawls/{job.id}/errors")

    assert response.status_code == 200
    assert response.json() == []


def test_get_crawl_errors(client, db_session):
    job = create_crawl_job(
        db=db_session,
        start_url="https://example.com",
        max_pages=5,
        max_depth=1,
    )

    failed_pages = [
        {
            "url": "https://example.com/broken-one",
            "error": "Connection timeout",
        },
        {
            "url": "https://example.com/broken-two",
            "error": "HTTP 404",
        },
    ]

    create_crawled_errors(
        db=db_session,
        job_id=job.id,
        failed_pages=failed_pages,
    )

    response = client.get(f"/api/crawls/{job.id}/errors")

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 2
    assert data[0]["url"] == "https://example.com/broken-one"
    assert data[0]["error_message"] == "Connection timeout"
    assert data[1]["url"] == "https://example.com/broken-two"
    assert data[1]["error_message"] == "HTTP 404"


def test_get_crawl_errors_pagination(client, db_session):
    job = create_crawl_job(
        db=db_session,
        start_url="https://example.com",
        max_pages=5,
        max_depth=1,
    )

    failed_pages = [
        {"url": "https://example.com/one", "error": "Error one"},
        {"url": "https://example.com/two", "error": "Error two"},
        {"url": "https://example.com/three", "error": "Error three"},
    ]

    create_crawled_errors(
        db=db_session,
        job_id=job.id,
        failed_pages=failed_pages,
    )

    response = client.get(
        f"/api/crawls/{job.id}/errors?skip=1&limit=1"
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["url"] == "https://example.com/two"


def test_get_crawl_errors_rejects_invalid_pagination(client, db_session):
    job = create_crawl_job(
        db=db_session,
        start_url="https://example.com",
        max_pages=5,
        max_depth=1,
    )

    response = client.get(f"/api/crawls/{job.id}/errors?skip=-1")
    assert response.status_code == 422

    response = client.get(f"/api/crawls/{job.id}/errors?limit=0")
    assert response.status_code == 422

    response = client.get(f"/api/crawls/{job.id}/errors?limit=101")
    assert response.status_code == 422


def test_get_crawl_errors_nonexistent_job(client):
    response = client.get("/api/crawls/999999/errors")

    assert response.status_code == 404
