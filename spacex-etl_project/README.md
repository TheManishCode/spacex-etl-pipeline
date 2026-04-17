# SpaceX ETL Project

This project extracts SpaceX launch data, transforms it into a clean schema, and loads it into PostgreSQL using incremental logic.

## Features

- Extracts launch data from `https://api.spacexdata.com/v5/launches`
- Cleans and normalizes payload fields
- Incremental loading using `MAX(launch_date)` watermark
- Duplicate protection with a database uniqueness constraint on `(mission_name, launch_date)`
- Data quality checks (null checks, row-count sanity, launch date validity)
- File-based ETL logging to `pipeline.log`

## Folder Structure

- `etl/extract.py`: Fetches SpaceX launches with retry handling
- `etl/transform.py`: Selects and normalizes fields
- `etl/load.py`: Incremental PostgreSQL load + uniqueness protection
- `etl/quality.py`: Data quality validation queries
- `etl/pipeline.py`: ETL orchestration and logging
- `.env.example`: Required database environment variables template

## Data Model

The `launches` table stores:

- `mission_name`
- `launch_date`
- `success`
- `details`

## Setup

1. Create and activate a virtual environment.
2. Install dependencies.
3. Create `.env` from `.env.example` and fill values.

PowerShell example:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Required `.env` keys:

- `DB_USER`
- `DB_PASSWORD`
- `DB_HOST`
- `DB_PORT`
- `DB_NAME`

## Run Locally

From this folder:

```powershell
python -m etl.pipeline
```

## Behavior Notes

- If the table is empty, all valid rows are inserted.
- On later runs, only rows with `launch_date > last_loaded_launch_date` are inserted.
- Uniqueness and deduplication are enforced to avoid duplicate launches.
- On load failures, exceptions are logged and re-raised (fail-fast behavior).

## Airflow Integration

This ETL is orchestrated from the parent project via DAG `spacex_etl_pipeline` with:

- `run_spacex_pipeline`
- `run_data_quality_checks`

See `../airflow_project/README.md` for orchestration setup and run commands.
