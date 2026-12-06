from fastapi import HTTPException
from fastapi import APIRouter , status , Depends , Query
from sqlalchemy.orm import Session

from app.schemas.crawls import CrawlRequest , CrawlResponse , CrawlJobResponse , CrawledPageResponse , CrawledErrorResponse

from app.db.dependencies import get_db
from app.db.crud.crawls import (
	create_crawl_job,
	start_crawl_job,
	create_crawled_pages,
	create_crawled_errors,
	complete_crawl_job,
	fail_crawl_job,
	get_crawl_job,
	get_crawled_pages,
	get_crawled_errors, 	
)

from app.services.crawler import crawl_website
from app.schemas.crawls import CrawlRequest, CrawlResponse



router = APIRouter(
	prefix = "/api/crawls",
	tags = ["Crawls"]
)



@router.post("", response_model = CrawlResponse , status_code = status.HTTP_201_CREATED)
def create_crawl(request : CrawlRequest , db : Session = Depends(get_db)):
	
	start_url = str(request.url)
	
	job = create_crawl_job(db , start_url , request.max_pages , request.max_depth)
	total_pages_crawled = 0
	total_pages_failed = 0
	
	try:
		start_crawl_job(db , job.id)		
		result = crawl_website( start_url , request.max_pages , request.max_depth)

		total_pages_crawled = result["total_pages_crawled"]
		total_pages_failed = result["total_pages_failed"]

		create_crawled_pages( db , job.id , result["pages"])
		create_crawled_errors( db, job.id , result["failed_pages"])

		completed_job = complete_crawl_job( db , job.id ,total_pages_crawled,total_pages_failed)  
		
		return CrawlResponse(
			message  = "Crawl completed successfully",
			job_id = completed_job.id,
			start_url = completed_job.start_url , 
			status = completed_job.status , 
			total_pages_crawled = completed_job.total_pages_crawled  , 
			total_pages_failed = completed_job.total_pages_failed
		)

	except Exception:
		try:
			fail_crawl_job(
				db,
				job.id,
				total_pages_crawled,
				total_pages_failed,
			)
		except Exception:
			pass
		raise



@router.get("/{job_id}",response_model = CrawlJobResponse)
def read_crawl_job(job_id : int , db : Session = Depends(get_db)):
	
	job = get_crawl_job(db,job_id)
	
	if job is None:
		raise HTTPException(
			status_code = status.HTTP_404_NOT_FOUND,
			detail  = f"CrawlJob with id : {job_id} not found"
		)
	return job

			 
@router.get("/{job_id}/pages" , response_model =list[CrawledPageResponse])
def read_crawled_pages(job_id : int , db: Session = Depends(get_db) ,skip: int = Query(default=0, ge=0), limit: int = Query(default=10, ge=1, le=100)):
	
	job = get_crawl_job(db, job_id)
	
	if job is None :
                raise HTTPException(
                        status_code = status.HTTP_404_NOT_FOUND,
                        detail  = f"CrawlJob with id : {job_id} not found"
                )
	pages = get_crawled_pages(db , job_id , skip , limit)
	return pages   


@router.get("/{job_id}/errors", response_model = list[CrawledErrorResponse])
def read_crawled_errors(job_id :int , db : Session = Depends(get_db) ,skip: int = Query(default=0, ge=0), limit: int = Query(default=10, ge=1, le=100)):
	job = get_crawl_job(db, job_id)
	if job is None :
		raise HTTPException(
			status_code = status.HTTP_404_NOT_FOUND,
			detail  = f"CrawlJob with id : {job_id} not found"
		)
	errors = get_crawled_errors(db, job_id , skip , limit)
	return errors
