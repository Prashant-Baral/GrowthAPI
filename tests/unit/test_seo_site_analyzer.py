from app.services.seo.site_analyzer import (
    check_duplicate_meta_descriptions,
    check_duplicate_titles,
    group_duplicate_values,
    normalize_text,
)


def test_duplicate_titles_generate_seo_003():
    pages = [
        {"url": "https://example.com/", "title": "Example Homepage"},
        {"url": "https://example.com/about", "title": "Example Homepage"},
    ]

    findings = check_duplicate_titles(pages)

    assert len(findings) == 1
    assert findings[0]["rule_id"] == "SEO-003"
    assert findings[0]["page_url"] is None
    assert findings[0]["evidence"]["affected_pages_count"] == 2
    assert findings[0]["evidence"]["affected_urls"] == [
        "https://example.com/",
        "https://example.com/about",
    ]


def test_duplicate_meta_descriptions_generate_seo_004():
    pages = [
        {
            "url": "https://example.com/",
            "meta_description": "A shared description.",
        },
        {
            "url": "https://example.com/about",
            "meta_description": "A shared description.",
        },
    ]

    findings = check_duplicate_meta_descriptions(pages)

    assert len(findings) == 1
    assert findings[0]["rule_id"] == "SEO-004"
    assert findings[0]["page_url"] is None
    assert findings[0]["evidence"]["affected_pages_count"] == 2


def test_duplicate_titles_ignore_case_and_whitespace():
    pages = [
        {"url": "https://example.com/", "title": "Example   Website"},
        {"url": "https://example.com/about", "title": " example website "},
    ]

    findings = check_duplicate_titles(pages)

    assert len(findings) == 1
    assert findings[0]["evidence"]["normalized_value"] == "example website"


def test_unique_titles_do_not_generate_findings():
    pages = [
        {"url": "https://example.com/", "title": "Homepage"},
        {"url": "https://example.com/about", "title": "About Us"},
    ]

    findings = check_duplicate_titles(pages)

    assert findings == []


def test_missing_and_empty_titles_are_ignored():
    pages = [
        {"url": "https://example.com/"},
        {"url": "https://example.com/about", "title": ""},
        {"url": "https://example.com/contact", "title": "   "},
    ]

    findings = check_duplicate_titles(pages)

    assert findings == []


def test_normalize_text_collapses_whitespace_and_case():
    result = normalize_text("  Example   WEBSITE \n Page  ")

    assert result == "example website page"


def test_group_duplicate_values_returns_matching_urls():
    pages = [
        {"url": "https://example.com/", "title": "Shared Title"},
        {"url": "https://example.com/about", "title": "shared title"},
        {"url": "https://example.com/contact", "title": "Unique Title"},
    ]

    duplicates = group_duplicate_values(pages, "title")

    assert duplicates == {
        "shared title": [
            "https://example.com/",
            "https://example.com/about",
        ]
    }


def test_missing_and_empty_meta_descriptions_are_ignored():
    pages = [
        {"url": "https://example.com/"},
        {"url": "https://example.com/about", "meta_description": ""},
        {
            "url": "https://example.com/contact",
            "meta_description": "   ",
        },
    ]

    findings = check_duplicate_meta_descriptions(pages)

    assert findings == []


def test_duplicate_meta_descriptions_ignore_case_and_whitespace():
    pages = [
        {
            "url": "https://example.com/",
            "meta_description": "A shared   description",
        },
        {
            "url": "https://example.com/about",
            "meta_description": " a shared description ",
        },
    ]

    findings = check_duplicate_meta_descriptions(pages)

    assert len(findings) == 1
    assert findings[0]["evidence"]["normalized_value"] == (
        "a shared description"
    )
