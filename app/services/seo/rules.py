TITLE_MIN_LENGTH = 30
TITLE_MAX_LENGTH = 60

META_DESCRIPTION_MIN_LENGTH = 70
META_DESCRIPTION_MAX_LENGTH = 160


# Central SEO rule catalogue
SEO_RULES = {

    "SEO-001": {
        "name": "Missing page title",
        "severity": "high",
        "scope": "page",
        "description": "The page does not have a valid title.",
        "recommendation": "Add a unique and descriptive title to the page."
    },

    "SEO-002": {
        "name": "Missing meta description",
        "severity": "medium",
        "scope": "page",
        "description": "The page does not have a valid meta description.",
        "recommendation": "Add a concise and relevant meta description."
    },

    "SEO-003": {
        "name": "Duplicate page titles",
        "severity": "high",
        "scope": "website",
        "description": "Multiple pages share the same title.",
        "recommendation": "Make page titles unique and descriptive."
    },

    "SEO-004": {
        "name": "Duplicate meta descriptions",
        "severity": "medium",
        "scope": "website",
        "description": "Multiple pages share the same meta description.",
        "recommendation": "Write distinct descriptions for affected pages."
    },

    "SEO-005": {
        "name": "Missing H1 heading",
        "severity": "medium",
        "scope": "page",
        "description": "The page does not contain a non-empty H1 heading.",
        "recommendation": "Add a descriptive H1 heading."
    },

    "SEO-006": {
        "name": "Multiple H1 headings",
        "severity": "low",
        "scope": "page",
        "description": "The page contains multiple non-empty H1 headings.",
        "recommendation": "Review the heading structure and use a clear primary H1."
    },

    "SEO-007": {
        "name": "Images missing alt attributes",
        "severity": "low",
        "scope": "page",
        "description": "One or more images are missing alt attributes.",
        "recommendation": "Add meaningful alternative text to informative images."
    },

    "SEO-008": {
        "name": "Noindex directive detected",
        "severity": "info",
        "scope": "page",
        "description": "The page contains a noindex directive.",
        "recommendation": "Confirm that the page is intentionally excluded from search engine indexing."
    },

    "SEO-009": {
        "name": "Missing canonical URL",
        "severity": "info",
        "scope": "page",
        "description": "The page does not declare a canonical URL.",
        "recommendation": "Review whether the page needs an explicit canonical URL."
    },

    "SEO-010": {
        "name": "Title length outside recommended range",
        "severity": "low",
        "scope": "page",
        "description": "The page title is outside the recommended character range.",
        "recommendation": "Review the title and aim for a concise, descriptive title."
    },

    "SEO-011": {
        "name": "Meta description length outside recommended range",
        "severity": "low",
        "scope": "page",
        "description": "The meta description is outside the recommended character range.",
        "recommendation": "Review the description and aim for a concise, informative summary."
    }

}
