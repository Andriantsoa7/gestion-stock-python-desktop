from pathlib import Path
import sys


def get_base_dir() -> Path:
    """Retourne le dossier de l'application, y compris en exécutable PyInstaller."""
    if getattr(sys, 'frozen', False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


BASE_DIR = get_base_dir()
DATA_DIR = BASE_DIR / 'data'
REPORTS_DIR = BASE_DIR / 'rapports'
DB_PATH = DATA_DIR / 'stock.db'


def ensure_runtime_directories() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
