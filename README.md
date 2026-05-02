# ⚡ SpikeAV Mini

A lightweight antivirus tool for Windows built with Python.

![Python](https://img.shields.io/badge/Python-3.14-blue) ![License](https://img.shields.io/badge/License-MIT-green) ![Platform](https://img.shields.io/badge/Platform-Windows-lightgrey)

---

## Features

- 🛡 **Manual Scan** — scan any folder for threats
- ☣ **Quarantine** — infected files are automatically moved to quarantine
- 🔍 **Real-Time Monitor** — watches a folder and reacts to new files instantly
- 📋 **Activity Logs** — full log of all actions
- 🔔 **Sound Alerts** — beep notifications for scan results

## Detection Methods

- **File name matching** — checks against a list of known malicious file names
- **MD5 hash matching** — compares file hashes against known threat signatures

> ⚠️ SpikeAV Mini is a learning/demo project. It does not replace a real antivirus.

---

## Requirements

- Python 3.10+
- [customtkinter](https://github.com/TomSchimansky/CustomTkinter)

```bash
pip install customtkinter
```

## Run

```bash
python main.py
```

## Project Structure

```
SpikeAV/
├── main.py          # UI (customtkinter dark glass theme)
├── scanner.py       # File scanner (name + MD5 hash)
├── quarantine.py    # Quarantine management
├── realtime.py      # Folder watcher
├── signatures.txt   # Threat signatures (editable)
├── logs.txt         # Activity log
└── quarantine/      # Quarantined files
```

## Adding Signatures

Edit `signatures.txt` and add:
- **File names** (e.g. `trojan.exe`)
- **MD5 hashes** (32 hex characters)

---

Made by [HR-CREATOR](https://github.com/HR-CREATOR)
