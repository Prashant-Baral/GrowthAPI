import pytest


@pytest.fixture
def valid_page():
    return {
        "url": "https://example.com/",
        "title": "A Complete Example Website Page Title",
        "meta_description": (
            "This is a sufficiently descriptive meta description "
            "for a typical example website page."
        ),
        "headings": [
            {"tag": "h1", "text": "Example Page"}
        ],
        "canonical_url": "https://example.com/",
        "robots": "index, follow",
        "images": [
            {
                "src": "https://example.com/image.jpg",
                "alt": "Example image",
                "has_alt": True,
                "srcset": None,
            }
        ],
    }
