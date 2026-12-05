from datetime import datetime, timezone
from sqlalchemy.orm import Session 
from app.db.models import CrawlJob , CrawledPage , CrawledError

def create_crawl_job( db: Session , start_url : str , max_pages : int , max_depth : int ) -> CrawlJob :

	job = CrawlJob( start_url =  start_url , max_pages = max_pages , max_depth = max_depth)
	
	try : 
		db.add(job)
		db.commit()
		db.refresh(job)
		return job

	except Exception as e:
		db.rollback()
		raise(e)


def create_crawled_pages( db : Session , job_id : int , pages : list[dict] ) -> list[CrawledPage] :

	page_records = []
	for page in pages :
		page_record = CrawledPage(
			job_id = job_id , 
			url = page["url"],
			title = page["title"],
			meta_description = page["meta_description"],
			canonical_url = page["canonical_url"],
			robots = page["robots"],
			headings = page["headings"],
			links = page["links"],
			images = page["images"],
			statistics = page["statistics"]
		)
		page_records.append(page_record)

	try:
		db.add_all(page_records)
		db.commit()
		
		for record in page_records:
			db.refresh(record)
		
		return page_records

	except Exception as e :
		db.rollback()
		raise(e)

def create_crawled_errors( db: Session , job_id : int , failed_pages: list[dict]) -> list[CrawledError]:

	error_records = []
	for page in failed_pages:
		error_record = CrawledError(
			job_id = job_id ,
			url = page["url"],
			error_message = page["error"],
		)
		error_records.append(error_record)
	
	try: 
		db.add_all(error_records)
		db.commit()
	
		for record in error_records:
			db.refresh(record)
		return error_records
	except Exception as e:
		db.rollback()
		raise(e)


def complete_crawl_job(db : Session , job_id: int , total_pages_crawled : int , total_pages_failed : int) -> CrawlJob:
	job = db.get(CrawlJob , job_id)
	if job is None:
		raise ValueError(f"CrawlJob with id ={job_id} not found")
	try:
		job.status = "completed" 
		job.total_pages_crawled = total_pages_crawled
		job.total_pages_failed = total_pages_failed 
		job.completed_at = datetime.now(timezone.utc)
		db.commit()
		db.refresh(job)
		return job
	except Exception as e:
		db.rollback()
		raise(e)
	
	
	
def start_crawl_job(db:Session , job_id : int ) -> CrawlJob:
	job = db.get(CrawlJob , job_id)
	if job is None:
		raise ValueError(f"CrawlJob with id ={job_id} not found")
	try:
		job.status = "running"
		db.commit()
		db.refresh(job)
		return job
	except Exception as e:
		db.rollback()
		raise(e)
