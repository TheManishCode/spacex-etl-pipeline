import os
from pathlib import Path
from typing import TypedDict, cast

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import URL


ENV_PATH = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=ENV_PATH)


class DbSettings(TypedDict):
    DB_USER: str
    DB_PASSWORD: str
    DB_HOST: str
    DB_PORT: str
    DB_NAME: str


def _read_required_env() -> DbSettings:
    required = {
        "DB_USER": os.getenv("DB_USER"),
        "DB_PASSWORD": os.getenv("DB_PASSWORD"),
        "DB_HOST": os.getenv("DB_HOST"),
        "DB_PORT": os.getenv("DB_PORT"),
        "DB_NAME": os.getenv("DB_NAME"),
    }
    missing = [key for key, value in required.items() if not value]
    if missing:
        raise ValueError(
            "Missing database environment variables: " + ", ".join(missing)
        )

    return {
        "DB_USER": cast(str, required["DB_USER"]),
        "DB_PASSWORD": cast(str, required["DB_PASSWORD"]),
        "DB_HOST": cast(str, required["DB_HOST"]),
        "DB_PORT": cast(str, required["DB_PORT"]),
        "DB_NAME": cast(str, required["DB_NAME"]),
    }


def run_quality_checks() -> None:
    settings = _read_required_env()

    db_url = URL.create(
        drivername="postgresql+psycopg2",
        username=settings["DB_USER"],
        password=settings["DB_PASSWORD"],
        host=settings["DB_HOST"],
        port=int(settings["DB_PORT"]),
        database=settings["DB_NAME"],
    )

    engine = create_engine(db_url)

    try:
        total_rows = int(pd.read_sql("SELECT COUNT(*) AS c FROM launches", engine).iloc[0, 0])
        null_rows = int(
            pd.read_sql(
                """
                SELECT COUNT(*) AS c
                FROM launches
                WHERE mission_name IS NULL OR launch_date IS NULL
                """,
                engine,
            ).iloc[0, 0]
        )
        bad_date_rows = int(
            pd.read_sql(
                """
                SELECT COUNT(*) AS c
                FROM launches
                WHERE launch_date < '2000-01-01'
                   OR launch_date > NOW() + INTERVAL '1 day'
                """,
                engine,
            ).iloc[0, 0]
        )

        if total_rows == 0:
            raise ValueError("Data quality failed: launches table has zero rows.")
        if null_rows > 0:
            raise ValueError(
                f"Data quality failed: found {null_rows} rows with null mission_name/launch_date."
            )
        if bad_date_rows > 0:
            raise ValueError(
                f"Data quality failed: found {bad_date_rows} rows with invalid launch_date values."
            )

        print(
            "Data quality checks passed: "
            f"rows={total_rows}, null_rows={null_rows}, bad_date_rows={bad_date_rows}"
        )
    finally:
        engine.dispose()
