from fastapi import FastAPI

from app.routes.crawls import router as crawls_router
from app.routes.seo import router as seo_router

app= FastAPI(title = "GrowthAPI" ,description = "The idea is to build an engine that accepts a website URL,crawls its pages,analyzes technical SEO issues, andreturns structured audit results through a REST API."
)


@app.get("/health")
async def check_health():
	return{"health":"all good"}


@app.get("/root")
async def root():
	return {
		"message":"Welcome to GrowthAPI",
		"status":"running"
	}

app.include_router(crawls_router)
app.include_router(seo_router)
