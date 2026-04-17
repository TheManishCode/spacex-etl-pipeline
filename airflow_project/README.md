# Airflow Project

This folder contains Airflow orchestration for the SpaceX ETL pipeline.

## What It Runs

DAG: `spacex_etl_pipeline`

Tasks:

- `run_spacex_pipeline`
- `run_data_quality_checks`

## Prerequisites

- Docker and Docker Compose
- Access to this monorepo root so the ETL folder can be mounted into Airflow containers

## Start Airflow

From this folder:

```powershell
docker-compose up airflow-webserver airflow-scheduler airflow-worker -d
```

## Stop Airflow

```powershell
docker-compose down
```

## Open UI

- URL: `http://localhost:8080`
- Default credentials (if using standard quick-start values): `airflow / airflow`

## DAG File

- `dags/spacex_etl_dag.py`

The DAG appends ETL project path from the mounted monorepo and sets DB environment variables for container-to-container connectivity.

## Useful Commands

```powershell
docker-compose ps
docker-compose logs airflow-scheduler
docker-compose logs airflow-worker
docker-compose exec airflow-scheduler airflow dags list
docker-compose exec airflow-scheduler airflow dags list-runs -d spacex_etl_pipeline
```
