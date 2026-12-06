from datetime import datetime
from pydantic import BaseModel, HttpUrl , Field ,ConfigDict 

class CrawlRequest(BaseModel):

	url : HttpUrl
	
	max_pages : int = Field(
		default = 10 , 
		ge = 1,
		le = 100
	)
	
	max_depth : int = Field(
		default = 2,
		ge = 0,
		le = 5,
	)

class CrawlResponse(BaseModel):
	message : str
	job_id : int
	start_url : HttpUrl
	status : str
	total_pages_crawled: int
	total_pages_failed: int

class CrawlJobResponse(BaseModel):

	model_config = ConfigDict(from_attributes = True)

	id : int
	start_url : str
	status : str
	max_pages : int
	max_depth : int
	total_pages_crawled : int
	total_pages_failed : int
	started_at : datetime
	completed_at : datetime | None		

class CrawledPageResponse(BaseModel):
	model_config = ConfigDict(from_attributes = True)
	

	id : int
	job_id : int
	url : str
	
	title : str | None
	meta_description : str | None
	canonical_url : str | None
	robots : str | None
	
	headings: list
	links : list 
	images : list
	statistics : dict

	status_code : int | None
	content_type : str | None
	response_url : str | None
	depth : int | None
	
	crawled_at : datetime
	
class CrawledErrorResponse(BaseModel):
	model_config = ConfigDict(from_attributes = True)
	
	id : int
	job_id  : int
	url : str
	error_message : str
	created_at : datetime
	
	




