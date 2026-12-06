# GrowthAPI --- Website Intelligence & SEO Audit Engine

GrowthAPI is a Python backend project that accepts a website URL, crawls
pages within configurable limits, extracts structured page information,
stores crawl results in PostgreSQL, and exposes the results through a
REST API.

The current milestone is a **working crawler + database + API MVP**. The
project focuses on building and understanding the core workflow before
adding production-scale infrastructure or advanced SEO scoring.

## Current capabilities

-   Fetch HTML pages using HTTPX and parse them with BeautifulSoup.
-   Crawl multiple same-host pages using breadth-first search (BFS).
-   Configure maximum pages and crawl depth.
-   Normalize URLs and avoid repeatedly crawling visited URLs.
-   Extract page titles, meta descriptions, headings, canonical URLs,
    robots directives, links, images, and basic statistics.
-   Store crawl jobs, successful page results, and failed-page details
    in PostgreSQL.
-   Track job status and successful/failed page counts.
-   Retrieve crawl jobs, pages, and errors through FastAPI endpoints.
-   Paginate page and error results.
-   Validate API input and pagination parameters with Pydantic.

## Technology stack

  Technology             Role
  ---------------------- -----------------------------------------
  Python 3.13.5          Main language
  FastAPI                REST API
  Pydantic v2            Request validation and response schemas
  HTTPX                  HTTP requests to target websites
  BeautifulSoup + lxml   HTML parsing
  PostgreSQL 18          Persistent relational storage
  SQLAlchemy 2.x         ORM and database sessions
  psycopg 3              PostgreSQL driver
  Alembic                Database schema migrations
  Pydantic Settings      Environment-based configuration
  Uvicorn                ASGI development server

## Architecture overview

``` text
Client
  |
  | HTTP request
  v
FastAPI route (app/routes/crawls.py)
  |
  +--> Pydantic schemas validate input/output
  |
  +--> CRUD functions create/update/read database records
  |
  +--> Crawler service fetches and parses website pages
  |
  v
PostgreSQL
  |
  +--> crawl_jobs
  +--> crawled_pages
  +--> crawled_errors
```

The current POST workflow is **synchronous**: the request remains open
while the crawler runs and results are saved. Background workers and
queues are not part of this MVP.

## Project structure

``` text
growthapi_project/
├── app/
│   ├── main.py
│   ├── routes/
│   │   └── crawls.py
│   ├── schemas/
│   │   └── crawls.py
│   ├── services/
│   │   └── crawler.py
│   └── db/
│       ├── dependencies.py
│       ├── session.py
│       ├── crud/
│       │   └── crawls.py
│       └── models/
│           └── crawls.py
├── alembic/
│   ├── env.py
│   └── versions/
├── docs/
│   ├── initial_setup.md
│   ├── database-integration.md
│   └── project-architecture-and-revision.md
├── scripts/
├── tests/
├── config.py
├── alembic.ini
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## API reference

The crawl router uses the prefix `/api/crawls`.

  -------------------------------------------------------------------------------
  Method                  Endpoint                        Purpose
  ----------------------- ------------------------------- -----------------------
  `POST`                  `/api/crawls`                   Create a crawl job,
                                                          crawl the website, and
                                                          persist results

  `GET`                   `/api/crawls/{job_id}`          Retrieve a crawl job
                                                          summary

  `GET`                   `/api/crawls/{job_id}/pages`    Retrieve successful
                                                          pages for a job

  `GET`                   `/api/crawls/{job_id}/errors`   Retrieve failed-page
                                                          records for a job

  `GET`                   `/health`                       Basic health response

  `GET`                   `/root`                         Welcome/status response
  -------------------------------------------------------------------------------

### Create a crawl

Example request:

``` json
{
  "url": "https://books.toscrape.com",
  "max_pages": 10,
  "max_depth": 2
}
```

`max_pages` defaults to `10` and must be between `1` and `100`.
`max_depth` defaults to `2` and must be between `0` and `5`.

A successful response includes the job ID, starting URL, final status,
and successful/failed page counts. The endpoint returns HTTP `201` when
the crawl workflow completes successfully.

### Retrieve pages and errors

Both collection endpoints support:

-   `skip`: number of records to skip; default `0`, minimum `0`.
-   `limit`: maximum records to return; default `10`, range `1`--`100`.

Examples:

``` text
GET /api/crawls/12
GET /api/crawls/12/pages?skip=0&limit=10
GET /api/crawls/12/errors?skip=0&limit=10
```

A request for a job ID that does not exist returns HTTP `404`. Invalid
query parameter values are rejected by FastAPI/Pydantic with HTTP `422`.

## Database design

The application uses three main tables:

-   `crawl_jobs`: one record per crawl operation, including its
    configuration, status, timestamps, and summary counts.
-   `crawled_pages`: one record per successfully crawled page, linked to
    its job.
-   `crawled_errors`: one record per failed page request, linked to its
    job.

A job can have many pages and many errors. The child tables reference
`crawl_jobs.id`. Structured headings, links, images, and statistics are
stored in JSON columns for the current MVP.

Alembic also maintains its own `alembic_version` table to track applied
migrations; it is not an application table.

## Run locally

### 1. Prerequisites

-   Python 3.13 or compatible version.
-   PostgreSQL installed and running.
-   Git.

### 2. Clone and enter the repository

``` bash
git clone <YOUR_REPOSITORY_URL>
cd growthapi_project
```

Replace the placeholder with the actual repository URL.

### 3. Create and activate a virtual environment

macOS/Linux:

``` bash
python3 -m venv venv
source venv/bin/activate
```

### 4. Install dependencies

``` bash
python -m pip install -r requirements.txt
```

### 5. Create the database and configure environment variables

Create a PostgreSQL database named `growthapi_db` (or choose another
name and use it consistently).

Copy the example environment file:

``` bash
cp .env.example .env
```

Set `DATABASE_URL` in `.env` using your local PostgreSQL credentials.
Example format:

``` env
DATABASE_URL=postgresql+psycopg://USERNAME:PASSWORD@localhost:5432/growthapi_db
```

Use your actual local role and authentication configuration. Keep `.env`
private; do not commit credentials.

### 6. Apply database migrations

``` bash
alembic upgrade head
```

### 7. Start the API

``` bash
uvicorn app.main:app --reload
```

Open the interactive API documentation at:

``` text
http://127.0.0.1:8000/docs
```

The health endpoint is available at `http://127.0.0.1:8000/health`.

## Testing

The repository contains scripts for testing crawler behavior, database
connectivity, persistence operations, schema validation, and failure
handling. Examples include:

``` bash
python -m scripts.test_crawler
python -m scripts.test_crawler_duplicates
python -m scripts.test_db
python -m scripts.test_schemas
python -m compileall app scripts
```

Run the scripts from the project root with the virtual environment
activated. Some database-related scripts require PostgreSQL and a valid
`.env` configuration.

The end-to-end API workflow has been manually verified: a crawl request
creates a job, crawls pages, saves successful pages and errors, updates
the job summary, and allows the stored records to be retrieved through
GET endpoints. Pagination, missing-job responses, request validation,
and failure handling have also been tested.

## Job lifecycle

``` text
pending -> running -> completed
                    \-> failed
```

A job can finish with status `completed` even when some individual page
requests failed: those page-level failures are stored in
`crawled_errors`, and the job summary records the failed count. The
`failed` job status is used when an unexpected exception interrupts the
overall workflow.

## Current MVP boundaries

The current implementation is intentionally limited. It does not yet
include:

-   Background execution, Celery, Redis, or a task queue.
-   Authentication or user-specific crawl history.
-   A frontend/dashboard.
-   Advanced SEO scoring or a comprehensive audit engine.
-   Production deployment configuration.
-   Comprehensive SSRF protections, private-network restrictions, or
    production-grade crawl politeness controls.
-   Advanced retries, scheduling, or distributed crawling.

The synchronous request/response design is suitable for the current
learning MVP, but long-running crawls will need a different execution
model before production use.

## Documentation

-   [`docs/initial_setup.md`](docs/initial_setup.md) --- initial
    milestones and crawler foundations.
-   [`docs/database-integration.md`](docs/database-integration.md) ---
    PostgreSQL, SQLAlchemy models, migrations, and persistence
    milestone.
-   [`docs/project-architecture-and-revision.md`](docs/project-architecture-and-revision.md)
    --- current architecture, API integration, workflow, and technical
    revision notes.

## Development approach

The project is being built incrementally:

1.  Understand the concept and why it is needed.
2.  Design a small implementation.
3.  Implement it.
4.  Test the behavior.
5.  Review and document the result.

The priority is a simple, working, testable MVP before adding
unnecessary complexity.

