import os
import sys
import traceback
from datetime import datetime

TARGET_FILES = os.environ.get("TARGET_FILES")
MANUSCRIPT = os.environ.get("MANUSCRIPT")
# Optional config import
try:
    from config import INPUT_DIR, OUTPUT_DIR, LOG_PREFIX
except ImportError:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    PROJECT_ROOT = os.path.abspath(os.path.join(BASE_DIR, ".."))

if MANUSCRIPT:
    INPUT_DIR = os.path.abspath(
        os.path.join(PROJECT_ROOT, "manuskript_input", MANUSCRIPT, "subchapters_text")
    )
else:
    INPUT_DIR = os.path.abspath(
        os.path.join(PROJECT_ROOT, "subchapters_text")
    )
OUTPUT_DIR = os.path.abspath(os.path.join(PROJECT_ROOT, "veredelt"))
LOG_PREFIX = "[VEREDLER]"


# -----------------------------
# Logging
# -----------------------------
def log(msg):
    timestamp = datetime.now().strftime("%H:%M:%S")
    print(f"{LOG_PREFIX} [{timestamp}] {msg}", flush=True)


# -----------------------------
# Core Verarbeitung
# -----------------------------
def process_file(input_path, output_path):
    try:
        with open(input_path, "r", encoding="utf-8") as f:
            text = f.read()

        # >>> HIER später Gemini / Transformation <<<
        processed_text = text.strip()

        with open(output_path, "w", encoding="utf-8") as f:
            f.write(processed_text)

        log(f"✔ Fertig: {os.path.basename(input_path)}")

    except Exception as e:
        log(f"✖ Fehler bei Datei: {input_path}")
        log(str(e))
        traceback.print_exc()


# -----------------------------
# Main Pipeline
# -----------------------------
def main():
    log("===== PIPELINE START =====")

    log(f"INPUT_DIR: {INPUT_DIR}")
    log(f"OUTPUT_DIR: {OUTPUT_DIR}")

    # Input prüfen
    if not os.path.exists(INPUT_DIR):
        log("❌ INPUT_DIR existiert nicht!")
        sys.exit(1)

    # Output sicherstellen
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    files = sorted(os.listdir(INPUT_DIR))

    if TARGET_FILES:
        selected = TARGET_FILES.split(",")
        files = [f for f in files if f in selected]

    if not files:
        log("⚠ Keine Dateien im Input-Ordner gefunden")
        return

    total = len(files)
    log(f"{total} Dateien gefunden")

    for i, filename in enumerate(files, 1):
        if not filename.endswith(".txt"):
            continue

        input_path = os.path.join(INPUT_DIR, filename)
        output_path = os.path.join(OUTPUT_DIR, filename)

        log(f"[{i}/{total}] Verarbeite: {filename}")

        process_file(input_path, output_path)

    log("===== PIPELINE END =====")


# -----------------------------
# Entry
# -----------------------------
if __name__ == "__main__":
    main()