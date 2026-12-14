from app.services.seo.page_analyzer import analyze_page


def test_noindex_generates_seo_008(valid_page):
    valid_page["robots"] = "index, noindex"

    findings = analyze_page(valid_page)

    assert any(f["rule_id"] == "SEO-008" for f in findings)


def test_index_follow_does_not_generate_seo_008(valid_page):
    valid_page["robots"] = "index, follow"

    findings = analyze_page(valid_page)

    assert not any(f["rule_id"] == "SEO-008" for f in findings)


def test_missing_canonical_generates_seo_009(valid_page):
    valid_page["canonical_url"] = None

    findings = analyze_page(valid_page)

    assert any(f["rule_id"] == "SEO-009" for f in findings)


def test_empty_canonical_generates_seo_009(valid_page):
    valid_page["canonical_url"] = "   "

    findings = analyze_page(valid_page)

    assert any(f["rule_id"] == "SEO-009" for f in findings)
