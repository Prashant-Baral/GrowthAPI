from app.services.seo.analyzer import analyze_site


def test_analyze_site_combines_page_and_site_findings():
    pages = [
        {
            "url": "https://example.com/",
            "title": "Shared Website Title",
            "meta_description": "Shared website description.",
            "headings": [],
            "canonical_url": None,
            "robots": "index, noindex",
            "images": [],
        },
        {
            "url": "https://example.com/about",
            "title": "Shared Website Title",
            "meta_description": "Shared website description.",
            "headings": [{"tag": "h1", "text": "About Us"}],
            "canonical_url": "https://example.com/about",
            "robots": "index, follow",
            "images": [],
        },
    ]

    findings = analyze_site(pages)
    rule_ids = [finding["rule_id"] for finding in findings]

    assert "SEO-010" in rule_ids
    assert "SEO-005" in rule_ids
    assert "SEO-008" in rule_ids
    assert "SEO-009" in rule_ids
    assert "SEO-003" in rule_ids
    assert "SEO-004" in rule_ids

    assert any(
        finding["rule_id"] == "SEO-003"
        and finding["scope"] == "website"
        for finding in findings
    )


def test_analyze_site_returns_no_findings_for_clean_pages(valid_page):
    findings = analyze_site([valid_page])

    assert findings == []


def test_analyze_site_returns_no_findings_for_empty_input():
    findings = analyze_site([])

    assert findings == []


def test_analyze_site_analyzes_each_page():
    pages = [
        {
            "url": "https://example.com/",
            "title": None,
            "meta_description": "A valid description for this page.",
            "headings": [{"tag": "h1", "text": "Homepage"}],
            "canonical_url": "https://example.com/",
            "robots": "index, follow",
            "images": [],
        },
        {
            "url": "https://example.com/about",
            "title": None,
            "meta_description": "Another valid description for this page.",
            "headings": [{"tag": "h1", "text": "About"}],
            "canonical_url": "https://example.com/about",
            "robots": "index, follow",
            "images": [],
        },
    ]

    findings = analyze_site(pages)

    missing_title_findings = [
        finding for finding in findings
        if finding["rule_id"] == "SEO-001"
    ]

    assert len(missing_title_findings) == 2
    assert {
        finding["page_url"] for finding in missing_title_findings
    } == {
        "https://example.com/",
        "https://example.com/about",
    }
