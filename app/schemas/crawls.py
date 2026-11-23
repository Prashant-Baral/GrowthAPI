from pydantic import BaseModel, HttpUrl , Field 

class CrawlRequest(BaseModel):

	url : HttpUrl
	
	max_pages : int = Field(
		default = 10 , 
		ge = 1,
		le = 100
	)


