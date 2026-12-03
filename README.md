# SYS.DIAG // IPS to TXT Converter

A lightweight, standalone Windows desktop utility for batch-converting Apple iOS/iPadOS diagnostic and crash logs (`.ips`) into plain text (`.txt`) files—ready for manual inspection, archiving, or AI/LLM analysis.

Built entirely with Python's standard library (`tkinter`, `pathlib`, `threading`, `ctypes`) featuring a custom borderless dark HUD interface and zero external runtime dependencies.

---

## Key Features

- **Dual Export Modes:**
  - **1:1 Mirror Export:** Converts each `.ips` file into a corresponding `.txt` file while preserving the original subfolder hierarchy.
  - **Consolidated Merge:** Combines all discovered `.ips` files into a single, timestamped `.txt` dump separated by clear file and modification-date headers.
- **Recursive Directory Scanning:** Optionally scans nested subdirectories or restricts extraction to the root source folder.
- **Custom Dark HUD Interface:** Borderless window design with a custom draggable title bar, Windows Taskbar integration via WinAPI, High-DPI display scaling, and themed modal dialogs.
- **Non-Blocking Multi-Threaded Engine:** Executes file I/O on a background worker thread with live telemetry logging, per-file error isolation (`Processed` / `Skipped` counters), and safe UTF-8 decoding fallbacks.

---

## Quick Start

### Option 1: Standalone Windows Executable (Recommended)
1. Go to the [**Releases**](../../releases) page and download `IPS_to_TXT_Converter.exe`.
2. Double-click the executable to launch the application—no Python installation required.

### Option 2: Run from Source
Requires **Python 3.10+** (standard library only):

```bash
git clone [https://github.com/](https://github.com/)<your-username>/ipaToTxtCONVERTER.git
cd ipaToTxtCONVERTER/ipaToTxtCONVERTER
python ipaToTxtCONVERTER.py
```

---

## Building the Executable

To package the script into a single standalone `.exe` using **PyInstaller**:

```bash
pip install pyinstaller
python -m PyInstaller --onefile --noconsole --name "IPS_to_TXT_Converter" ipaToTxtCONVERTER.py
```

The compiled binary will be generated in `dist/IPS_to_TXT_Converter.exe`.

---

## Consolidated Output Format

When **Consolidate Output** is enabled, logs are merged into `merged_ips_YYYYMMDD_HHMMSS.txt` using the following delimiter format:

```text
============ AccessoryCrash-2026-11-28-143210.ips === 2026-11-28 14:32:10 ====

{
  "bug_type" : "305",
  "timestamp" : "2026-11-28 14:32:10.00 +0100",
  ...
}
```

---

## License

This project is open-source and available under the [MIT License](LICENSE).
