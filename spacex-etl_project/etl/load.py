import os
import logging
from pathlib import Path
from typing import TypedDict, cast

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.sql import text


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


def _ensure_uniqueness_constraint(engine) -> None:
    # Keep one row per logical launch key before applying a DB-level uniqueness guarantee.
    lock_sql = text("SELECT pg_advisory_xact_lock(hashtext('spacex_launches_uniqueness_lock'))")
    table_exists_sql = text("SELECT to_regclass('public.launches')")
    dedupe_sql = text(
        """
        DELETE FROM launches a
        USING launches b
        WHERE a.ctid < b.ctid
          AND a.mission_name = b.mission_name
          AND a.launch_date = b.launch_date;
        """
    )
    constraint_sql = text(
        """
        DO $$
        BEGIN
            IF NOT EXISTS (
                SELECT 1
                FROM pg_constraint
                WHERE conname = 'uq_launches_mission_name_launch_date'
            ) THEN
                ALTER TABLE launches
                ADD CONSTRAINT uq_launches_mission_name_launch_date
                UNIQUE (mission_name, launch_date);
            END IF;
        END
        $$;
        """
    )

    with engine.begin() as conn:
        conn.execute(lock_sql)
        table_name = conn.execute(table_exists_sql).scalar()
        if not table_name:
            return
        conn.execute(dedupe_sql)
        conn.execute(constraint_sql)


def _log_and_raise(message: str, error: Exception) -> None:
    logging.exception(message)
    raise error


def load(df) -> None:
    engine = None
    try:
        if not ENV_PATH.exists():
            raise FileNotFoundError(f".env file not found at: {ENV_PATH}")

        if df is None or df.empty:
            raise ValueError("No data to load. The input DataFrame is empty.")

        settings = _read_required_env()

        try:
            port_value = int(settings["DB_PORT"])
        except ValueError as exc:
            raise ValueError("DB_PORT must be a valid integer.") from exc

        db_url = URL.create(
            drivername="postgresql+psycopg2",
            username=settings["DB_USER"],
            password=settings["DB_PASSWORD"],
            host=settings["DB_HOST"],
            port=port_value,
            database=settings["DB_NAME"],
        )
        engine = create_engine(db_url)

        if "launch_date" not in df.columns:
            raise ValueError("Expected 'launch_date' column for incremental loading.")

        df = df.copy()
        df["launch_date"] = pd.to_datetime(df["launch_date"], errors="coerce")
        df = df[df["launch_date"].notna()]

        try:
            query = "SELECT COUNT(*) AS row_count, MAX(launch_date) AS last_date FROM launches"
            stats = pd.read_sql(query, engine).iloc[0]
            row_count = int(stats["row_count"])
            last_date_value = stats["last_date"]
        except SQLAlchemyError:
            # First run may not have the table yet.
            row_count = 0
            last_date_value = None

        if row_count > 0 and last_date_value is not None and not pd.isna(last_date_value):
            parsed_last_date = pd.to_datetime(str(last_date_value), errors="coerce")
            if pd.notna(parsed_last_date):
                df = df[df["launch_date"] > parsed_last_date]

        if not df.empty:
            df.to_sql("launches", engine, if_exists="append", index=False)
            _ensure_uniqueness_constraint(engine)
            print(f"New records inserted: {len(df)}")
        else:
            print("No new data to insert")

    except (SQLAlchemyError, OSError, ValueError) as e:
        _log_and_raise("Error while loading data", e)
    except Exception as e:
        _log_and_raise("Unexpected error while loading data", e)
    finally:
        if engine is not None:
            engine.dispose()