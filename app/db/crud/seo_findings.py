from sqlalchemy.orm import Session

from app.db.models import CrawledPage, SEOFinding


def create_seo_findings(db: Session , job_id : int , findings : list[dict]):

	if not findings:
		return []

	finding_records = []

	try:
		pages = db.query(CrawledPage).filter(
			CrawledPage.job_id == job_id
		).all()
		page_id_by_url = {
			page.url : page.id
			for page in pages
		}
		for finding in findings:
			if finding["scope"] == "page":
				page_id  = page_id_by_url.get(finding["page_url"])
				if page_id is None:
					raise ValueError (
						f"Could not find crawled page: {finding['page_url']}"
					)
			else:
				page_id  = None

			finding_record = SEOFinding(
				job_id = job_id ,
				page_id = page_id,
				rule_id = finding["rule_id"],
				name = finding["name"],
				severity = finding["severity"],
				scope = finding["scope"],
				description = finding["description"],
				evidence = finding["evidence"],
				recommendation = finding["recommendation"]
			)
			finding_records.append(finding_record)

		db.add_all(finding_records)
		db.commit()
		for finding_record in finding_records:
			db.refresh(finding_record)
		return finding_records
	except Exception:
		db.rollback()
		raise


def get_seo_findings(db : Session , job_id : int , skip: int = 0 , limit : int = 10) -> list[SEOFinding] :
	return(
		db.query(SEOFinding)
		.filter(SEOFinding.job_id == job_id)
		.order_by(SEOFinding.id)
		.offset(skip)
		.limit(limit)
		.all()
	)


def delete_seo_findings(db: Session , job_id : int ) -> int:

	try:
		delete_count = db.query(SEOFinding).filter(
			SEOFinding.job_id == job_id
		).delete()
		db.commit()
		return delete_count
	except Exception:
		db.rollback()
		raise

def replace_seo_findings(db: Session , job_id : int ,findings: list[dict] ) -> list[SEOFinding] :

	try :
		db.query(SEOFinding).filter(SEOFinding.job_id == job_id).delete()
		pages = db.query(CrawledPage).filter(CrawledPage.job_id == job_id).all()
		page_id_by_url = {
			page.url : page.id
			for page in pages
		}
		finding_records= []
		for finding in findings :
			if finding["scope"] == "page":
				page_id  = page_id_by_url.get(finding["page_url"])
				if page_id is None:
					raise ValueError (
						 f"Could not find crawled page: {finding['page_url']}"
					)
			else:
				page_id = None
			finding_record = SEOFinding(
				job_id = job_id ,
				page_id = page_id,
				rule_id = finding["rule_id"],
				name = finding["name"],
				severity = finding["severity"],
				scope = finding["scope"],
				description = finding["description"],
				evidence = finding["evidence"],
				recommendation = finding["recommendation"]
			)
			finding_records.append(finding_record)

		db.add_all(finding_records)
		db.commit()
		for finding_record in finding_records:
			db.refresh(finding_record)
		return finding_records

	except Exception:
		db.rollback()
		raise

def count_seo_findings(db : Session , job_id : int ) -> int :

	findings_count  = (db.query(SEOFinding).filter(SEOFinding.job_id == job_id).count() )
	return findings_count
