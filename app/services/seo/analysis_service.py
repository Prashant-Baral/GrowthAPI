from sqlalchemy.orm import Session

from app.db.crud.crawls import (
	get_crawl_job,
	get_crawled_pages,
)
from app.db.crud.seo_findings import replace_seo_findings
from app.db.models import SEOFinding
from app.services.seo.analyzer import analyze_site


def analyze_crawl_job(db :Session, job_id: int) -> list[SEOFinding]:


	job = get_crawl_job(db , job_id)
	if job is None:
		raise LookupError(f"Crawl job with ID {job_id} not found")
	if job.status != "completed":
		raise ValueError(
			f"Crawl job {job_id} must be completed before SEO analysis. "
			f"Current status: {job.status}"
		)
	pages = get_crawled_pages(db, job_id , skip = 0 , limit = job.max_pages )

	page_data= []
	for page in pages:
		data = {
			"url" : page.url,
			"title" : page.title,
			"meta_description" : page.meta_description,
			"headings" : page.headings,
			"images" : page.images,
			"robots" : page.robots,
			"canonical_url" : page.canonical_url,
		}
		page_data.append(data)
	findings = analyze_site(page_data)
	saved_findings =replace_seo_findings(db,job_id,findings)
	return saved_findings
