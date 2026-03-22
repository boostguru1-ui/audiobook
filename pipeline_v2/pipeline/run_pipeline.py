"""
========================================================
AI HÖRBUCH PIPELINE - STABLE ORCHESTRATOR
========================================================
Startpunkt: output/cleaned/*.txt

Pipeline:
TXT → JSON → CHUNKS → AUDIO → QUALITY → AUTOFIX
========================================================
"""

import subprocess
import os
import time
import json

# ========================================================
# CONFIG
# ========================================================

SCRIPTS = [
    ("Structure Parser", "scripts/structure_parser.py"),
    ("Chunker", "scripts/chunker.py"),
    ("Chunks → TXT", "scripts/chunks_to_txt.py"),
    ("TTS Generator", "scripts/hoerbuch_generator.py"),
    ("Quality Check", "scripts/quality.py"),
    ("Auto Fix", "scripts/auto_fix.py"),
]

REQUIRED_DIRS = [
    "output",
    "output/cleaned",
    "output/structured",
    "output/chunks",
    "output/audio"
]

INPUT_DIR = "input/cleaned"

# ========================================================
# SETUP
# ========================================================

def ensure_directories():
    print("\n📁 Prüfe Ordnerstruktur...")

    for d in REQUIRED_DIRS:
        if not os.path.exists(d):
            os.makedirs(d)
            print(f"➕ erstellt: {d}")
        else:
            print(f"✔ vorhanden: {d}")


def check_input_files():
    print("\n📄 Prüfe Input Dateien...")

    if not os.path.exists(INPUT_DIR):
        print(f"❌ Input Ordner fehlt: {INPUT_DIR}")
        return False

    files = [f for f in os.listdir(INPUT_DIR) if f.endswith(".txt")]

    if not files:
        print("❌ Keine TXT Dateien gefunden in output/cleaned/")
        return False

    print(f"✔ {len(files)} Dateien gefunden")
    return True


# ========================================================
# EXECUTION
# ========================================================

def run_script(name, path):
    print("\n" + "=" * 50)
    print(f"🚀 STARTE: {name}")
    print("=" * 50)

    if not os.path.exists(path):
        print(f"❌ Script fehlt: {path}")
        return False

    process = subprocess.Popen(
        ["python", path],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True
    )

    for line in process.stdout:
        print(line.strip())

    process.wait()

    if process.returncode != 0:
        print(f"❌ Fehler in {name}")
        return False

    print(f"✅ Fertig: {name}")
    return True


def quality_has_errors():
    path = "output/quality_results.json"

    if not os.path.exists(path):
        return False

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    for item in data:
        if item.get("status") != "OK":
            return True

    return False


# ========================================================
# PIPELINE
# ========================================================

def run_pipeline():
    print("\n===== PIPELINE START =====")

    ensure_directories()

    if not check_input_files():
        print("\n❌ Pipeline gestoppt (kein Input)")
        return

    for name, path in SCRIPTS:
        success = run_script(name, path)

        if not success:
            print("\n❌ PIPELINE ABGEBROCHEN")
            return

    print("\n===== PIPELINE FERTIG =====")


# ========================================================
# MAIN
# ========================================================

if __name__ == "__main__":
    start = time.time()

    run_pipeline()

    end = time.time()
    print(f"\n⏱️ Dauer: {round(end - start, 2)} Sekunden")