from app.services.seo.rules import SEO_RULES


def _build_site_finding(rule_id: str, duplicate_value: str, urls: list) -> dict:
    rule = SEO_RULES[rule_id]

    return {
        "rule_id": rule_id,
        "name": rule["name"],
        "severity": rule["severity"],
        "scope": rule["scope"],
        "description": rule["description"],
        "page_url": None,
        "evidence": {
            "field": "title" if rule_id == "SEO-003" else "meta_description",
            "normalized_value": duplicate_value,
            "affected_pages_count": len(urls),
            "affected_urls": urls,
        },
        "recommendation": rule["recommendation"],
    }

def normalize_text(value: str) -> str:
    return " ".join(value.split()).casefold()


def group_duplicate_values(pages: list[dict], field: str) -> dict:
    grouped_values = {}

    for page in pages:
        value = page.get(field)

        if not value or not value.strip():
            continue

        normalized_value = normalize_text(value)

        grouped_values.setdefault(normalized_value, []).append(page["url"])

    duplicates = {
        value: urls
        for value, urls in grouped_values.items()
        if len(urls) > 1
    }

    return duplicates

def check_duplicate_titles(pages: list[dict]) -> list:
    duplicates = group_duplicate_values(pages, "title")

    findings = []

    for duplicate_value, urls in duplicates.items():
        finding = _build_site_finding(
            "SEO-003",
            duplicate_value,
            urls
        )

        findings.append(finding)

    return findings

def check_duplicate_meta_descriptions(pages: list[dict]) -> list:
    duplicates = group_duplicate_values(pages, "meta_description")

    findings = []

    for duplicate_value, urls in duplicates.items():
        finding = _build_site_finding(
            "SEO-004",
            duplicate_value,
            urls
        )

        findings.append(finding)

    return findings
