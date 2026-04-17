# Data Pipeline Monorepo

This repository contains two coordinated projects:

- `spacex-etl_project`: ETL logic (extract, transform, incremental load, quality checks)
- `airflow_project`: Airflow orchestration for scheduling and monitoring the ETL

## Repository Structure

- `spacex-etl_project/`
- `airflow_project/`
- `.gitignore`

## Quick Start

1. Start Airflow services from `airflow_project`.
2. Open Airflow UI at `http://localhost:8080`.
3. Trigger DAG `spacex_etl_pipeline`.

## Project Docs

- ETL details: `spacex-etl_project/README.md`
- Airflow details: `airflow_project/README.md`

## Notes

- Root `.gitignore` excludes environment files, virtual environments, Airflow runtime artifacts, and generated caches.
- This monorepo is managed as a single `main` branch.
