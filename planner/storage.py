import json
from pathlib import Path
import os
import tempfile
from threading import RLock


BASE_DIR = Path(__file__).resolve().parent.parent
DB_DIR = BASE_DIR / "db"

DB_DIR.mkdir(parents=True, exist_ok=True)

storage_lock = RLock()


def read_data(filename):
    """Read data from a JSON file."""

    file_path = DB_DIR / filename

    with storage_lock:
        if not file_path.exists():
            return []

        with open(file_path, "r", encoding="utf-8") as file:
            return json.load(file)


def write_data(filename, data):
    """Safely write data to a JSON file."""

    file_path = DB_DIR / filename
    temp_path = None

    with storage_lock:
        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=DB_DIR,
                delete=False
            ) as file:
                temp_path = Path(file.name)
                json.dump(data, file, indent=4)

            os.replace(temp_path, file_path)

        finally:
            if temp_path is not None:
                temp_path.unlink(missing_ok=True)
