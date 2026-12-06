from datetime import datetime , timezone 
from app.db.session import Base 
from sqlalchemy import String ,Integer ,  DateTime , func , ForeignKey , JSON , Text
from sqlalchemy.orm import Mapped,mapped_column, relationship 
from typing import List , Any 

class CrawlJob(Base):

	__tablename__ = "crawl_jobs"
	id : Mapped[int] = mapped_column( primary_key = True)
	start_url : Mapped[str] = mapped_column(String(2048) , nullable = False )
	status : Mapped[str] = mapped_column ( String(20) , default = "pending" , nullable = False)
	max_pages : Mapped[int] = mapped_column( Integer , nullable = False )
	max_depth : Mapped[int] = mapped_column(Integer , nullable = False) 
	total_pages_crawled : Mapped[int] = mapped_column(Integer , default = 0  , nullable = False)
	total_pages_failed : Mapped[int] = mapped_column(Integer , default = 0 , nullable = False)
	
	started_at  : Mapped[datetime] = mapped_column(
		DateTime(timezone = True ) , 
		default = lambda: datetime.now(timezone.utc),
		server_default=func.now(),
		nullable = False
	)

	completed_at : Mapped[datetime | None] = mapped_column(
		DateTime(timezone = True),
		nullable = True 
	) 

	pages : Mapped[List["CrawledPage"]] = relationship(
		back_populates = "job" ,
		cascade ="all,delete-orphan"
	)
	errors : Mapped[List["CrawledError"]] = relationship(
		back_populates = "job" ,
		cascade = "all,delete-orphan"
	)

class CrawledPage(Base):

	__tablename__ = "crawled_pages"
	id : Mapped[int] = mapped_column( primary_key = True)
	job_id : Mapped[int] = mapped_column(
		ForeignKey("crawl_jobs.id", ondelete = "CASCADE"),
		index = True,
		nullable = False,
	)
	url : Mapped[str] = mapped_column( String(2048) , nullable = False )
	title : Mapped[str | None] = mapped_column( String(2048) , nullable = True) 
	meta_description : Mapped[str | None] = mapped_column( String , nullable = True )
	canonical_url : Mapped[str | None] = mapped_column( String(2048) , nullable = True)
	robots : Mapped[str | None] = mapped_column(String(255), nullable = True)

	headings : Mapped[dict[str , Any] | list[Any] | None] = mapped_column(
		JSON , 
		nullable = True,
	)
	links : Mapped[dict[str , Any] | list[Any] | None] = mapped_column(
		JSON,
		nullable = True,
	)
	images : Mapped[dict[str , Any] | list[Any] | None] = mapped_column(
                JSON,
                nullable = True,
        )
	statistics : Mapped[dict[str , Any] | list[Any] | None] = mapped_column(
                JSON,
                nullable = True,
        )
	crawled_at: Mapped[datetime] = mapped_column(
		DateTime(timezone=True),
		default=lambda: datetime.now(timezone.utc),
		server_default=func.now(),
		nullable=False,
	)
	status_code: Mapped[int | None] = mapped_column(Integer, nullable = True)
	content_type : Mapped[str | None] = mapped_column(String(255) , nullable = True)
	response_url : Mapped[str | None] = mapped_column(String(2048) , nullable = True)
	depth : Mapped[int |None] = mapped_column(Integer , nullable = True)
	job : Mapped["CrawlJob"] = relationship(back_populates = "pages")

class CrawledError(Base):
	__tablename__ = "crawled_errors"
	id : Mapped[int] = mapped_column( primary_key = True)
	job_id : Mapped[int] = mapped_column(
                ForeignKey("crawl_jobs.id", ondelete = "CASCADE"),
                index = True,
                nullable = False,
        )
	url : Mapped[str] = mapped_column( String(2048) , nullable = False)
	error_message: Mapped[str] = mapped_column( Text, nullable = False)
	created_at : Mapped[datetime] = mapped_column(
                DateTime(timezone=True),  
                default=lambda: datetime.now(timezone.utc),
                server_default=func.now(),
                nullable=False,
        )
	
	job : Mapped["CrawlJob"] = relationship(back_populates = "errors")


	
	
