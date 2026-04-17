# SpaceX ETL Data Pipeline

A simple ETL project that fetches SpaceX launch data from the public API, cleans it, and loads it into PostgreSQL.

## What This Project Does

- Extracts launch data from the SpaceX API endpoint:
  - https://api.spacexdata.com/v5/launches
- Transforms the raw payload into a cleaner tabular format
- Loads the transformed data into a PostgreSQL table named launches

## Project Structure

- etl/extract.py: Calls the SpaceX API and returns a pandas DataFrame
- etl/transform.py: Selects and cleans fields
- etl/load.py: Writes data to PostgreSQL using SQLAlchemy
- etl/pipeline.py: Orchestrates extract -> transform -> load
- requirements.txt: Python dependencies
- .env.example: Sample database environment variables

## Data Fields Loaded

The pipeline keeps and transforms these fields:

- mission_name (from name)
- launch_date (from date_utc, parsed as datetime)
- success
- details

## Prerequisites

- Python 3.10+
- PostgreSQL running locally or remotely
- A database created for this pipeline (example: spacex_db)

## Setup

1. Clone the repository and move into the project folder.
2. Create and activate a virtual environment.
3. Install dependencies.
4. Create your .env file.

Example (PowerShell on Windows):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Then edit .env with your actual PostgreSQL credentials.

Required environment variables:

- DB_USER
- DB_PASSWORD
- DB_HOST
- DB_PORT
- DB_NAME

## Run the Pipeline

Run from the repository root:

```powershell
python -m etl.pipeline
```

## Notes

- On API rate limiting (HTTP 429), extraction retries up to 5 times with a 5-second wait.
- The loader currently uses if_exists="replace", so each run replaces the launches table.

## Troubleshooting

- Connection errors:
  - Verify PostgreSQL is running and reachable from your host.
  - Confirm .env values are correct.
- psycopg2 install issues:
  - Ensure you are using the virtual environment and reinstall dependencies.
- Module import errors:
  - Run using python -m etl.pipeline from the project root, not from inside etl.

## Future Improvements

- Incremental loads instead of full table replacement
- Add logging instead of print statements
- Add automated tests for each ETL stage
- Add scheduling (Task Scheduler, cron, or orchestration tool)
