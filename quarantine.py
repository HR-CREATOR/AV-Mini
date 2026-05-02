import os
import shutil
from datetime import datetime

QUARANTINE_DIR = os.path.join(os.path.dirname(__file__), "quarantine")
LOG_FILE = os.path.join(os.path.dirname(__file__), "logs.txt")


def _ensure_dir():
    os.makedirs(QUARANTINE_DIR, exist_ok=True)


def _log(message):
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        f.write(f"[{timestamp}] {message}\n")


def move_to_quarantine(filepath):
    """Muta un fisier in folderul de carantina."""
    _ensure_dir()
    if not os.path.exists(filepath):
        return False

    filename = os.path.basename(filepath)
    dest = os.path.join(QUARANTINE_DIR, filename)

    # Daca exista deja un fisier cu acelasi nume, adauga timestamp
    if os.path.exists(dest):
        name, ext = os.path.splitext(filename)
        ts = datetime.now().strftime("%Y%m%d%H%M%S")
        dest = os.path.join(QUARANTINE_DIR, f"{name}_{ts}{ext}")

    try:
        shutil.move(filepath, dest)
        _log(f"[CARANTINA] Mutat: {filepath} -> {dest}")
        return True
    except (PermissionError, OSError) as e:
        _log(f"[EROARE] Nu s-a putut muta {filepath}: {e}")
        return False


def list_quarantine():
    """Returneaza lista numelor fisierelor din carantina."""
    _ensure_dir()
    return os.listdir(QUARANTINE_DIR)


def delete_from_quarantine(filename):
    """Sterge permanent un fisier din carantina."""
    path = os.path.join(QUARANTINE_DIR, filename)
    if os.path.exists(path):
        try:
            os.remove(path)
            _log(f"[STERS] {filename} eliminat din carantina.")
            return True
        except (PermissionError, OSError) as e:
            _log(f"[EROARE] Nu s-a putut sterge {filename}: {e}")
    return False
