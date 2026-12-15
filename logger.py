
import csv
from datetime import datetime
from pathlib import Path


LOG_DIR = Path("logs")
LOG_FILE = LOG_DIR / "generation_log.csv"

LOG_DIR.mkdir(exist_ok=True)


def log_generation(image_id, theme, title, status, error=""):
    """Записывает результат обработки изображения в CSV."""

    file_exists = LOG_FILE.exists()

    with LOG_FILE.open(
        "a",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        writer = csv.writer(file, delimiter=";")

        if not file_exists:
            writer.writerow([
                "id",
                "theme",
                "title",
                "status",
                "timestamp",
                "error"
            ])

        writer.writerow([
            image_id,
            theme,
            title,
            status,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            error
        ])
