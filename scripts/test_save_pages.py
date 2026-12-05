from app.db.session import SessionLocal 
from app.db.crud.crawls import create_crawled_pages 
from app.services.crawler import crawl_website

db = SessionLocal()

try : 
	result = crawl_website(
		start_url="https://books.toscrape.com",
		max_pages = 5 , 
		max_depth = 1 ,
	)
	print(result)	
	saved_pages = create_crawled_pages( db = db , job_id = 2 , pages = result["pages"] )
	print(f"Pages saved: {len(saved_pages)}")

	for page in saved_pages:
		print(f"ID : {page.id} | URL : {page.url}")

finally:
	db.close()
