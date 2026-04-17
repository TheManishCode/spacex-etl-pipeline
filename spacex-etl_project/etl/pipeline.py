import logging
from pathlib import Path

try:
    from etl.extract import extract
    from etl.transform import transform
    from etl.load import load
except ModuleNotFoundError:
    # Fallback for direct script execution: python etl/pipeline.py
    from extract import extract
    from transform import transform
    from load import load


LOG_FILE = Path(__file__).resolve().parent.parent / "pipeline.log"


def _configure_logging() -> None:
    try:
        LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
        with LOG_FILE.open("a", encoding="utf-8"):
            pass
    except OSError as exc:
        raise OSError(f"Unable to create or write to log file at {LOG_FILE}") from exc

    logging.basicConfig(
        filename=LOG_FILE,
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
    )


_configure_logging()

def run_pipeline():
    logging.info("Pipeline started")

    try:
        df = extract()
        logging.info("Extract complete")

        if df is None:
            raise ValueError("Extraction failed. Stopping pipeline.")

        df = transform(df)
        logging.info("Transform complete")

        load(df)
        logging.info("Load complete")
        logging.info("Pipeline completed successfully")
    except Exception as e:
        logging.exception("Pipeline failed")
        raise

if __name__ == "__main__":
    run_pipeline()