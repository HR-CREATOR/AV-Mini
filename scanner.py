import os
import hashlib
from datetime import datetime

SIGNATURES_FILE = os.path.join(os.path.dirname(__file__), "signatures.txt")
LOG_FILE = os.path.join(os.path.dirname(__file__), "logs.txt")


def _load_signatures():
    """Incarca semnaturile din signatures.txt (hash MD5 sau nume fisier)."""
    if not os.path.exists(SIGNATURES_FILE):
        return set(), set()
    hashes = set()
    names = set()
    with open(SIGNATURES_FILE, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if len(line) == 32 and all(c in "0123456789abcdefABCDEF" for c in line):
                hashes.add(line.lower())
            else:
                names.add(line.lower())
    return hashes, names


def _md5(filepath):
    """Calculeaza hash MD5 al unui fisier."""
    h = hashlib.md5()
    try:
        with open(filepath, "rb") as f:
            for chunk in iter(lambda: f.read(8192), b""):
                h.update(chunk)
        return h.hexdigest()
    except (PermissionError, OSError):
        return None


def _log(message):
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        f.write(f"[{timestamp}] {message}\n")


def scan_folder(folder, progress_callback=None):
    """
    Scaneaza recursiv un folder.
    progress_callback(current, total) - apelata pentru fiecare fisier scanat.
    Returneaza lista de cai catre fisierele suspecte.
    """
    hashes, names = _load_signatures()
    threats = []

    _log(f"Scan inceput: {folder}")

    # Numara toate fisierele mai intai
    all_files = []
    for root, dirs, files in os.walk(folder):
        for filename in files:
            all_files.append(os.path.join(root, filename))

    total = len(all_files)

    for i, filepath in enumerate(all_files):
        filename = os.path.basename(filepath)

        if progress_callback:
            progress_callback(i + 1, total)

        # Verifica dupa nume
        if filename.lower() in names:
            _log(f"[AMENINTARE-NUME] {filepath}")
            threats.append(filepath)
            continue

        # Verifica dupa hash MD5
        file_hash = _md5(filepath)
        if file_hash and file_hash in hashes:
            _log(f"[AMENINTARE-HASH] {filepath} ({file_hash})")
            threats.append(filepath)

    _log(f"Scan terminat. {len(threats)} amenintare(i) gasite.")
    return threats


def is_threat(filepath):
    """Verifica daca un singur fisier este suspect. Folosit de realtime."""
    hashes, names = _load_signatures()
    filename = os.path.basename(filepath).lower()
    if filename in names:
        return True
    file_hash = _md5(filepath)
    if file_hash and file_hash in hashes:
        return True
    return False
