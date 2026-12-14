from app.db.crud.crawls import (
    create_crawl_job,
    create_crawled_pages,
    get_crawled_pages,
)


def test_create_and_get_crawled_pages(db_session):
    job = create_crawl_job(
        db=db_session,
        start_url="https://example.com",
        max_pages=10,
        max_depth=2,
    )

    pages = [
        {
            "url": "https://example.com/",
            "title": "Example Homepage",
            "meta_description": "Welcome to the Example website.",
            "canonical_url": "https://example.com/",
            "robots": "index, follow",
            "headings": {
                "h1": ["Welcome to Example"],
                "h2": ["About Us", "Our Services"],
            },
            "links": {
                "internal": ["/about", "/services"],
                "external": ["https://python.org"],
            },
            "images": [
                {"src": "/logo.png", "alt": "Example Logo"},
            ],
            "statistics": {
                "word_count": 120,
                "image_count": 1,
                "link_count": 3,
            },
            "status_code": 200,
            "content_type": "text/html",
            "response_url": "https://example.com/",
            "depth": 0,
        },
        {
            "url": "https://example.com/about",
            "title": "About Example",
            "meta_description": "Learn more about our company.",
            "canonical_url": "https://example.com/about",
            "robots": "index, follow",
            "headings": {
                "h1": ["About Our Company"],
                "h2": ["Our Mission"],
            },
            "links": {
                "internal": ["/", "/services"],
                "external": [],
            },
            "images": [
                {"src": "/team.png", "alt": "Our Team"},
            ],
            "statistics": {
                "word_count": 85,
                "image_count": 1,
                "link_count": 2,
            },
            "status_code": 200,
            "content_type": "text/html",
            "response_url": "https://example.com/about",
            "depth": 1,
        },
    ]

    created_pages = create_crawled_pages(
        db=db_session,
        job_id=job.id,
        pages=pages,
    )

    assert len(created_pages) == 2

    for page in created_pages:
        assert page.id is not None
        assert page.job_id == job.id

    retrieved_pages = get_crawled_pages(
        db=db_session,
        job_id=job.id,
    )

    assert len(retrieved_pages) == 2
    assert retrieved_pages[0].url == "https://example.com/"
    assert retrieved_pages[0].title == "Example Homepage"
    assert retrieved_pages[1].url == "https://example.com/about"
    assert retrieved_pages[1].title == "About Example"
    assert retrieved_pages[0].status_code == 200
    assert retrieved_pages[0].content_type == "text/html"
    assert retrieved_pages[0].depth == 0
    assert retrieved_pages[0].headings == pages[0]["headings"]
    assert retrieved_pages[0].links == pages[0]["links"]
    assert retrieved_pages[0].images == pages[0]["images"]
    assert retrieved_pages[0].statistics == pages[0]["statistics"]


def test_get_crawled_pages_pagination(db_session):
    job = create_crawl_job(
        db=db_session,
        start_url="https://example.org",
        max_pages=10,
        max_depth=2,
    )

    pages = [
        {
            "url": "https://example.org/",
            "title": "Homepage",
            "meta_description": "Homepage description.",
            "canonical_url": "https://example.org/",
            "robots": "index, follow",
            "headings": {"h1": ["Homepage"]},
            "links": {"internal": [], "external": []},
            "images": [],
            "statistics": {"word_count": 100},
            "status_code": 200,
            "content_type": "text/html",
            "response_url": "https://example.org/",
            "depth": 0,
        },
        {
            "url": "https://example.org/about",
            "title": "About Page",
            "meta_description": "About page description.",
            "canonical_url": "https://example.org/about",
            "robots": "index, follow",
            "headings": {"h1": ["About"]},
            "links": {"internal": [], "external": []},
            "images": [],
            "statistics": {"word_count": 80},
            "status_code": 200,
            "content_type": "text/html",
            "response_url": "https://example.org/about",
            "depth": 1,
        },
        {
            "url": "https://example.org/contact",
            "title": "Contact Page",
            "meta_description": "Contact page description.",
            "canonical_url": "https://example.org/contact",
            "robots": "index, follow",
            "headings": {"h1": ["Contact"]},
            "links": {"internal": [], "external": []},
            "images": [],
            "statistics": {"word_count": 60},
            "status_code": 200,
            "content_type": "text/html",
            "response_url": "https://example.org/contact",
            "depth": 1,
        },
    ]

    create_crawled_pages(
        db=db_session,
        job_id=job.id,
        pages=pages,
    )

    retrieved_pages = get_crawled_pages(
        db=db_session,
        job_id=job.id,
        skip=1,
        limit=1,
    )

    assert len(retrieved_pages) == 1
    assert retrieved_pages[0].url == "https://example.org/about"
    assert retrieved_pages[0].title == "About Page"



def test_create_crawled_pages_with_empty_input(db_session):
    job = create_crawl_job(
        db=db_session,
        start_url="https://example.com",
        max_pages=10,
        max_depth=2,
    )

    existing_page = {
        "url": "https://example.com/",
        "title": "Example Homepage",
        "meta_description": "Welcome to Example.",
        "canonical_url": "https://example.com/",
        "robots": "index, follow",
        "headings": {"h1": ["Welcome"]},
        "links": {"internal": [], "external": []},
        "images": [],
        "statistics": {"word_count": 120},
        "status_code": 200,
        "content_type": "text/html",
        "response_url": "https://example.com/",
        "depth": 0,
    }

    create_crawled_pages(
        db=db_session,
        job_id=job.id,
        pages=[existing_page],
    )

    result = create_crawled_pages(
        db=db_session,
        job_id=job.id,
        pages=[],
    )

    assert result == []

    retrieved_pages = get_crawled_pages(
        db=db_session,
        job_id=job.id,
    )

    assert len(retrieved_pages) == 1
    assert retrieved_pages[0].url == "https://example.com/"
    assert retrieved_pages[0].title == "Example Homepage"
