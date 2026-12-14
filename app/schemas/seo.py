from datetime import datetime

from pydantic import BaseModel, ConfigDict


class SEOFindingResponse(BaseModel):

	model_config = ConfigDict( from_attributes = True)

	id : int
	job_id : int
	page_id : int | None = None
	rule_id : str
	name : str
	severity :str
	scope : str
	description : str
	evidence : dict
	recommendation : str
	created_at : datetime

class SEOFindingsResponse(BaseModel):
	findings : list[SEOFindingResponse]
	total : int
	skip : int
	limit : int
