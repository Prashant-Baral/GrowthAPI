from fastapi import APIRouter , status
from app.schemas.crawls import CrawlRequest


router = APIRouter(
	prefix = "/api/crawls",
	tags = ["Crawls"]
)


@router.post("", status_code = status.HTTP_202_ACCEPTED)
async def create_crawl(request : CrawlRequest):
	
	return {
		"message": "Crawl request accepted",
		"url" : str(request.url),
		"max_pages": request.max_pages, 
		"status":"pending"
	}
