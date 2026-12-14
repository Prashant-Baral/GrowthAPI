from app.services.seo.page_analyzer import analyze_page


def test_valid_page_has_no_findings(valid_page):
    findings = analyze_page(valid_page)

    assert findings == []


def test_missing_title_generates_seo_001(valid_page):
    valid_page["title"] = None

    findings = analyze_page(valid_page)

    assert any(f["rule_id"] == "SEO-001" for f in findings)


def test_empty_title_generates_seo_001(valid_page):
    valid_page["title"] = "   "

    findings = analyze_page(valid_page)

    assert any(f["rule_id"] == "SEO-001" for f in findings)


def test_missing_meta_description_generates_seo_002(valid_page):
    valid_page["meta_description"] = None

    findings = analyze_page(valid_page)

    assert any(f["rule_id"] == "SEO-002" for f in findings)


def test_empty_meta_description_generates_seo_002(valid_page):
    valid_page["meta_description"] = "   "

    findings = analyze_page(valid_page)

    assert any(f["rule_id"] == "SEO-002" for f in findings)
