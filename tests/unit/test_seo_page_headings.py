from app.services.seo.page_analyzer import analyze_page


def test_missing_h1_generates_seo_005(valid_page):
    valid_page["headings"] = [
        {"tag": "h2", "text": "Introduction"}
    ]

    findings = analyze_page(valid_page)

    assert any(f["rule_id"] == "SEO-005" for f in findings)


def test_empty_h1_generates_seo_005(valid_page):
    valid_page["headings"] = [
        {"tag": "h1", "text": "   "}
    ]

    findings = analyze_page(valid_page)

    assert any(f["rule_id"] == "SEO-005" for f in findings)


def test_multiple_h1_generates_seo_006(valid_page):
    valid_page["headings"] = [
        {"tag": "h1", "text": "First heading"},
        {"tag": "h1", "text": "Second heading"},
    ]

    findings = analyze_page(valid_page)

    assert any(f["rule_id"] == "SEO-006" for f in findings)
