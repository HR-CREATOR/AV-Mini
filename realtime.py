import os
import time
import scanner
import quarantine


def watch_folder(folder, is_running_fn, on_threat_callback):
    """
    Monitorizeaza un folder pentru fisiere noi.
    
    - folder: calea folderului de monitorizat
    - is_running_fn: functie lambda care returneaza True cat timp monitorizarea e activa
    - on_threat_callback: apelata cu calea fisierului suspect
    """
    known_files = set(os.listdir(folder)) if os.path.exists(folder) else set()

    while is_running_fn():
        try:
            current_files = set(os.listdir(folder))
            new_files = current_files - known_files

            for filename in new_files:
                filepath = os.path.join(folder, filename)
                if os.path.isfile(filepath):
                    # Asteapta putin sa termine scrierea fisierului
                    time.sleep(0.5)
                    if scanner.is_threat(filepath):
                        quarantine.move_to_quarantine(filepath)
                        on_threat_callback(filepath)

            known_files = current_files
        except OSError:
            pass

        time.sleep(2)
