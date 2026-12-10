from fastapi import HTTPException
from fastapi import APIRouter , Depends , status , Query
from sqlalchemy.orm import Session

from app.db.dependencies import get_db
from app.db.crud.crawls import get_crawl_job
from app.db.crud.seo_findings import ( get_seo_findings,count_seo_findings )

from app.services.seo.analysis_service import analyze_crawl_job
from app.schemas.seo import SEOFindingResponse, SEOFindingsResponse


router = APIRouter(
		prefix = "/api/crawls",
		tags = ["SEO"]
	)

@router.post("/{job_id}/analyze", response_model = list[SEOFindingResponse] )
def create_seo_finding(job_id : int , db: Session = Depends(get_db) ):

	try:
		findings = analyze_crawl_job(db , job_id)


	except LookupError as e:
		raise HTTPException(status.HTTP_404_NOT_FOUND , detail = str(e))
	except ValueError as e:
		raise HTTPException(status.HTTP_409_CONFLICT, detail = str(e))

	return findings


@router.get("/{job_id}/findings" ,response_model = SEOFindingsResponse)
def read_seo_findings(job_id : int ,skip : int = Query(0 , ge = 0 ) , limit : int = Query(10 , ge =1 , le = 100),  db : Session = Depends(get_db)):

	job = get_crawl_job(db , job_id )
	if job is None :
		raise HTTPException(status.HTTP_404_NOT_FOUND , detail = f"CrawlJob with id : {job_id} not found" )
	findings = get_seo_findings(db, job_id , skip , limit)
	total = count_seo_findings(db, job_id)
	return {
		"findings" : findings ,
		"total" : total ,
		"skip" : skip,
		"limit" :limit,
	}
