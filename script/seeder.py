from pathlib import Path
import sys

project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, project_root.as_posix())

from app.seeder import seed_data  # noqa: E402


if __name__ == "__main__":
    seed_data()
