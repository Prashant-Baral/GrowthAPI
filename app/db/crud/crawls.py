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

	except Exception:
		db.rollback()
		raise


def create_crawled_pages( db : Session , job_id : int , pages : list[dict] ) -> list[CrawledPage] :
	
	if not pages:
		return []

	page_records = []
	for page in pages :
		page_record = CrawledPage(
			job_id = job_id , 
			url = page["url"],
			status_code = page["status_code"],
			content_type = page["content_type"],
			response_url = page["response_url"],
			depth = page["depth"],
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

	except Exception:
		db.rollback()
		raise

def create_crawled_errors( db: Session , job_id : int , failed_pages: list[dict]) -> list[CrawledError]:

	if not failed_pages:
		return []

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
	except Exception:
		db.rollback()
		raise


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
	except Exception:
		db.rollback()
		raise
	
	
	
def start_crawl_job(db:Session , job_id : int ) -> CrawlJob:
	job = db.get(CrawlJob , job_id)
	if job is None:
		raise ValueError(f"CrawlJob with id ={job_id} not found")
	try:
		job.status = "running"
		db.commit()
		db.refresh(job)
		return job
	except Exception:
		db.rollback()
		raise

def fail_crawl_job(db:Session , job_id:int  , total_pages_crawled :int , total_pages_failed :int) -> CrawlJob :
	
	job = db.get(CrawlJob , job_id)
	
	if job is None:
		raise ValueError(f"CrawlJob with id :{job_id} not found")
	
	try:
		job.status = "failed"
		job.total_pages_crawled = total_pages_crawled 
		job.total_pages_failed = total_pages_failed
		job.completed_at = datetime.now(timezone.utc)
		
		db.commit()
		db.refresh(job)
		return job
	
	except Exception:
		db.rollback()
		raise

def get_crawl_job(db: Session, job_id: int) -> CrawlJob | None:
	
	job = db.get(CrawlJob, job_id)
	return job


def get_crawled_pages( db : Session , job_id :int , skip : int = 0 , limit : int = 10) -> list[CrawledPage]:
	
	return(
		db.query(CrawledPage)
		.filter(CrawledPage.job_id == job_id)
		.order_by(CrawledPage.id)
		.offset(skip)
		.limit(limit)
		.all()
	)

def get_crawled_errors(db : Session , job_id :int , skip : int = 0  , limit : int = 10) -> list[CrawledError] :
	
	return(
		db.query(CrawledError)
		.filter(CrawledError.job_id == job_id)
		.order_by(CrawledError.id)
		.offset(skip)
		.limit(limit)
		.all()
	)
