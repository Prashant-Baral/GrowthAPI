from app.services.seo.rules import (
	META_DESCRIPTION_MAX_LENGTH,
	META_DESCRIPTION_MIN_LENGTH,
	TITLE_MAX_LENGTH,
	TITLE_MIN_LENGTH,
)
from app.services.seo.rules import SEO_RULES as seo_rules


def _build_page_finding(rule_id: str , page: dict , evidence : dict ) -> dict:

	rule = seo_rules[rule_id]
	return{
	"rule_id" : rule_id,
	"name" : rule["name"],
	"severity" : rule["severity"],
	"scope" : rule["scope"],
	"description" : rule["description"],
	"page_url": page["url"],
	"evidence" : evidence ,
	"recommendation" : rule["recommendation"]
	}



def check_missing_title(page : dict) -> dict | None :
	title = page.get("title")
	if title is None or title.strip() == "":
		return _build_page_finding(
			rule_id ="SEO-001",
			page =page ,
			evidence = {
				"field" :"title",
				"observed_value" : title,
				"expected_condition" : "non_empty_title"
			}
		)
	return None

def check_missing_meta_description(page : dict ) -> dict | None :
	meta_description = page.get("meta_description")
	if meta_description is None or meta_description.strip() == "":
		return _build_page_finding(
			rule_id = "SEO-002",
			page = page ,
			evidence = {
				"field" : "meta_description",
				"observed_value" :meta_description ,
				"expected_condition": "non_empty_meta_description"
			}
		)
	return None


def check_missing_h1(page:dict) -> dict | None:

	headings = page.get("headings",[])
	h1_headings = []
	for heading in headings :
		if heading["tag"] == "h1" and heading["text"].strip():
			h1_headings.append(heading)

	if(len(h1_headings)) == 0 :
		return _build_page_finding(
			rule_id  = "SEO-005",
			page = page ,
			evidence = {
				"field" : "headings",
				"observed_value" : h1_headings ,
				"expected_condition" : "at_least_one_non_empty_h1"
			}
		)

	return None

def check_multiple_h1(page:dict) -> dict | None :

	headings = page.get("headings",[])
	h1_headings  = []
	for heading in headings :
		if heading["tag"] == "h1" and heading["text"].strip():
			h1_headings.append(heading)

	if (len(h1_headings)) > 1 :
		return _build_page_finding(
			rule_id = "SEO-006",
			page = page ,
			evidence = {
				"field" : "headings",
				"observed_value" : h1_headings ,
				"expected_condition" : "exactly_one_non_empty_h1" ,
			}
		)

	return None


def check_missing_image_alt(page:dict) -> dict | None:

	images = page.get("images",[])
	alt_images  = []
	for image in images :
		if not image["has_alt"]:
			alt_images.append(image)

	if alt_images:
		return _build_page_finding(
			rule_id = "SEO-007",
			page = page,
			evidence = {
				"field" : "images",
				"total_images" : len(images),
				"images_missing_alt" : len(alt_images),
				"affected_image_urls" : [image["src"] for image in alt_images],
				"expected_condition" : "all_informative_images_have_alt_attributes",
			}
		)
	return None

def check_noindex(page : dict ) -> dict | None :

	robots = page.get("robots","")
	directives =robots.lower().split(",")

	for robot in directives:
		if robot.strip() == "noindex" :
			return _build_page_finding(
				rule_id = "SEO-008",
				page = page,
				evidence = {
					"field" : "robots",
					"observed_value" : robots,
					"expected_condition" :"page_should_be_indexable",
				}
		)

	return None




def check_missing_canonical(page:dict) -> dict | None:

	canonical = page.get("canonical_url" ,"")
	if canonical is None or canonical.strip() == "":
		return _build_page_finding(
			rule_id = "SEO-009",
			page = page,
			evidence = {
				"field" :"canonical_url",
				"observed_value" :canonical,
				"expected_condition" : "canonical_url_should_be_present",
			}
		)
	return None

def check_title_length(page:dict) -> dict |None :
	title = page.get("title","")
	if title is None or title.strip() == "":
		return None
	length = len(title.strip())
	if length <TITLE_MIN_LENGTH or length > TITLE_MAX_LENGTH:
		return _build_page_finding(
			rule_id ="SEO-010",
			page = page,
			evidence = {
				"field" : "title",
				"observed_value" : title,
				"observed_length" : length,
				"minimum_length": TITLE_MIN_LENGTH,
				"maximum_length": TITLE_MAX_LENGTH,
			}
		)
	return None

def check_meta_description_length(page:dict) -> dict | None:
	meta_description = page.get("meta_description","")
	if meta_description is None or meta_description.strip() == "":
		return None
	length = len(meta_description.strip())
	if length < META_DESCRIPTION_MIN_LENGTH or length > META_DESCRIPTION_MAX_LENGTH:
		return _build_page_finding(
			rule_id = "SEO-011",
			page = page ,
			evidence = {
				"field" : "meta_description",
				"observed_value" :meta_description,
				"observed_length" : length   ,
				"minimum_length": META_DESCRIPTION_MIN_LENGTH,
				"maximum_length": META_DESCRIPTION_MAX_LENGTH,
			}
		)
	return None


def analyze_page(page: dict) -> list:

	checks = [
		check_missing_title,
		check_missing_meta_description,
		check_missing_image_alt,
		check_title_length,
		check_missing_canonical,
		check_noindex,
		check_meta_description_length,
		check_multiple_h1,
		check_missing_h1,
	]
	findings =[]
	for check in checks:
		finding = check(page)
		if finding :
			findings.append(finding)

	return findings
