from app.services.seo.page_analyzer import analyze_page


def test_image_without_alt_attribute_generates_seo_007(valid_page):
    valid_page["images"] = [
        {
            "src": "https://example.com/image.jpg",
            "alt": "",
            "has_alt": False,
            "srcset": None,
        }
    ]

    findings = analyze_page(valid_page)

    assert any(f["rule_id"] == "SEO-007" for f in findings)


def test_image_with_empty_alt_attribute_does_not_generate_seo_007(
    valid_page,
):
    valid_page["images"] = [
        {
            "src": "https://example.com/decorative.jpg",
            "alt": "",
            "has_alt": True,
            "srcset": None,
        }
    ]

    findings = analyze_page(valid_page)

    assert not any(f["rule_id"] == "SEO-007" for f in findings)
