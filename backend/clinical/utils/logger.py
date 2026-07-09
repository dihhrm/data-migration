from datetime import datetime, timezone
import uuid
from pathlib import Path
import json

from config import settings

LOG_DIR = Path(settings.BASE_DIR) / "logs"
LOG_DIR.mkdir(exist_ok=True)


class Logger:
    def __init__(self) -> None:
        self.migration_id = str(uuid.uuid4())
        self.started_at = datetime.now(timezone.utc)
        self.finished_at = None
        self.patients_processed = 0
        self.patients_succeeded = 0
        self.patients_failed = 0
        self.observations_migrated = 0
        self.retries = 0
        self.last_patient_id = None

    def log_patient_success(self, patient_id: str, observations_migrated: int = 0):
        self.patients_processed += 1
        self.patients_succeeded += 1
        self.observations_migrated += observations_migrated
        self.last_patient_id = patient_id

    def log_patient_failure(self, patient_id: str):
        self.patients_processed += 1
        self.patients_failed += 1
        self.last_patient_id = patient_id

    def log_retry(self):
        self.retries += 1

    def write_log(self) -> Path:
        self.finished_at = datetime.now(timezone.utc)

        log_struct = {
            "migration_id": self.migration_id,
            "started_at": self.started_at.isoformat(),
            "finished_at": self.finished_at.isoformat(),
            "patients_processed": self.patients_processed,
            "patients_succeeded": self.patients_succeeded,
            "patients_failed": self.patients_failed,
            "observations_migrated": self.observations_migrated,
            "retries": self.retries,
            "last_patient_id": self.last_patient_id,
        }

        log_path = LOG_DIR / "migration_logs.json"
        with open(log_path, "w") as file:
            json.dump(log_struct, file, indent=2)

        return log_path
