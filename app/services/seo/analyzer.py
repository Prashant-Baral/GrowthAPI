from app.services.seo.page_analyzer import analyze_page

from app.services.seo.site_analyzer import (
    check_duplicate_titles,
    check_duplicate_meta_descriptions
)



def analyze_site(pages: list[dict]) -> list:
    findings = []

    for page in pages:
        page_findings = analyze_page(page)
        findings.extend(page_findings)

    findings.extend(check_duplicate_titles(pages))
    findings.extend(check_duplicate_meta_descriptions(pages))

    return findings
