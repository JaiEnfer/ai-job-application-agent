from datetime import datetime
from pathlib import Path

from app.jobs.collect_arbeitnow import collect_jobs
from app.jobs.match_scorer import update_all_scores
from app.letters.generate_materials import generate_for_matched_jobs


LOG_DIR = Path("logs")
LOG_DIR.mkdir(exist_ok=True)

LOG_FILE = LOG_DIR / "pipeline.log"


def write_log(message: str) -> None:
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{timestamp}] {message}"
    print(line)

    with LOG_FILE.open("a", encoding="utf-8") as file:
        file.write(line + "\n")


def run_pipeline() -> dict:
    write_log("Pipeline started")

    try:
        collect_result = collect_jobs()
        write_log(f"Collect result: {collect_result}")

        score_result = update_all_scores()
        write_log(f"Score result: {score_result}")

        material_result = generate_for_matched_jobs(limit=10)
        write_log(f"Material result: {material_result}")

        result = {
            "status": "success",
            "collect": collect_result,
            "score": score_result,
            "materials": material_result,
        }

        write_log("Pipeline finished successfully")
        return result

    except Exception as error:
        write_log(f"Pipeline failed: {repr(error)}")
        return {
            "status": "failed",
            "error": repr(error),
        }


if __name__ == "__main__":
    print(run_pipeline())