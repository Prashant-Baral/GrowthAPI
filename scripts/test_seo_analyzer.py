
from app.services.seo.analyzer import analyze_site


# =====================================================
# TEST 1: Clean website - no SEO issues
# =====================================================

clean_pages = [
    {
        "url": "https://example.com/about",
        "title": "Learn About Our Company and Our Mission",
        "meta_description": (
            "Discover our company, our mission, and the "
            "people working together to deliver great services."
        ),
        "canonical_url": "https://example.com/about",
        "robots": "index, follow",
        "headings": [
            {"tag": "h1", "text": "About Our Company"}
        ],
        "images": [
            {"src": "https://example.com/team.jpg", "has_alt": True}
        ]
    },
    {
        "url": "https://example.com/services",
        "title": "Explore Our Professional Services Today",
        "meta_description": (
            "Explore our professional services and discover "
            "how we can help your business achieve its goals."
        ),
        "canonical_url": "https://example.com/services",
        "robots": "index, follow",
        "headings": [
            {"tag": "h1", "text": "Our Services"}
        ],
        "images": []
    }
]

findings = analyze_site(clean_pages)

print("\nTEST 1 - Clean website")
print("Total findings:", len(findings))

assert findings == []

print("PASSED")


# =====================================================
# TEST 2: Website with multiple SEO issues
# =====================================================

problematic_pages = [
    {
        "url": "https://example.com/about",
        "title": "About Our Company",
        "meta_description": "Learn about our company",
        "canonical_url": None,
        "robots": "",
        "headings": [
            {"tag": "h1", "text": "About Us"}
        ],
        "images": []
    },
    {
        "url": "https://example.com/team",
        "title": "ABOUT OUR COMPANY",
        "meta_description": "Learn about our company",
        "canonical_url": None,
        "robots": "",
        "headings": [],
        "images": []
    },
    {
        "url": "https://example.com/blog",
        "title": "Latest Articles",
        "meta_description": "Explore our latest articles",
        "canonical_url": "https://example.com/blog",
        "robots": "noindex",
        "headings": [
            {"tag": "h1", "text": "Blog"},
            {"tag": "h1", "text": "Latest News"}
        ],
        "images": [
            {
                "src": "https://example.com/image.jpg",
                "has_alt": False
            }
        ]
    }
]

findings = analyze_site(problematic_pages)

print("\nTEST 2 - Multiple SEO issues")
print("Total findings:", len(findings))

rule_ids = [finding["rule_id"] for finding in findings]

print("Rule IDs:", rule_ids)

assert len(findings) == 14

assert "SEO-003" in rule_ids
assert "SEO-004" in rule_ids
assert "SEO-005" in rule_ids
assert "SEO-006" in rule_ids
assert "SEO-007" in rule_ids
assert "SEO-008" in rule_ids
assert "SEO-009" in rule_ids
assert "SEO-010" in rule_ids
assert "SEO-011" in rule_ids

assert all(
    "rule_id" in finding
    and "name" in finding
    and "severity" in finding
    and "scope" in finding
    and "evidence" in finding
    and "recommendation" in finding
    for finding in findings
)

print("PASSED")


# =====================================================
# TEST 3: Duplicate normalization
# =====================================================

duplicate_pages = [
    {
        "url": "https://example.com/page1",
        "title": "About Our Company",
        "meta_description": "Learn About Our Company"
    },
    {
        "url": "https://example.com/page2",
        "title": "ABOUT OUR COMPANY",
        "meta_description": "LEARN ABOUT OUR COMPANY"
    },
    {
        "url": "https://example.com/page3",
        "title": " About   Our   Company ",
        "meta_description": " Learn   About   Our   Company "
    }
]

findings = analyze_site(duplicate_pages)

title_findings = [
    finding for finding in findings
    if finding["rule_id"] == "SEO-003"
]

description_findings = [
    finding for finding in findings
    if finding["rule_id"] == "SEO-004"
]

print("\nTEST 3 - Duplicate normalization")
print("Duplicate title findings:", len(title_findings))
print("Duplicate description findings:", len(description_findings))

assert len(title_findings) == 1
assert len(description_findings) == 1

assert title_findings[0]["evidence"]["affected_pages_count"] == 3
assert description_findings[0]["evidence"]["affected_pages_count"] == 3

print("PASSED")


# =====================================================
# TEST 4: Empty website
# =====================================================

findings = analyze_site([])

print("\nTEST 4 - Empty website")
print("Total findings:", len(findings))

assert findings == []

print("PASSED")


# =====================================================
# FINAL RESULT
# =====================================================

print("\n===================================")
print("ALL SEO ANALYZER TESTS PASSED!")
print("===================================")
