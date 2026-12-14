from app.services.seo.page_analyzer import analyze_page


def test_title_below_minimum_generates_seo_010(valid_page):
    valid_page["title"] = "T" * 29

    findings = analyze_page(valid_page)

    assert any(f["rule_id"] == "SEO-010" for f in findings)


def test_title_above_maximum_generates_seo_010(valid_page):
    valid_page["title"] = "T" * 61

    findings = analyze_page(valid_page)

    assert any(f["rule_id"] == "SEO-010" for f in findings)


def test_title_at_minimum_length_is_valid(valid_page):
    valid_page["title"] = "T" * 30

    findings = analyze_page(valid_page)

    assert not any(f["rule_id"] == "SEO-010" for f in findings)


def test_title_at_maximum_length_is_valid(valid_page):
    valid_page["title"] = "T" * 60

    findings = analyze_page(valid_page)

    assert not any(f["rule_id"] == "SEO-010" for f in findings)


def test_meta_description_below_minimum_generates_seo_011(valid_page):
    valid_page["meta_description"] = "D" * 69

    findings = analyze_page(valid_page)

    assert any(f["rule_id"] == "SEO-011" for f in findings)


def test_meta_description_above_maximum_generates_seo_011(valid_page):
    valid_page["meta_description"] = "D" * 161

    findings = analyze_page(valid_page)

    assert any(f["rule_id"] == "SEO-011" for f in findings)


def test_meta_description_at_minimum_length_is_valid(valid_page):
    valid_page["meta_description"] = "D" * 70

    findings = analyze_page(valid_page)

    assert not any(f["rule_id"] == "SEO-011" for f in findings)


def test_meta_description_at_maximum_length_is_valid(valid_page):
    valid_page["meta_description"] = "D" * 160

    findings = analyze_page(valid_page)

    assert not any(f["rule_id"] == "SEO-011" for f in findings)
