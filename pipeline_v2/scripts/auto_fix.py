import os
import json
import subprocess

# Pfade
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DATA_DIR = os.path.join(BASE_DIR, "data")
QUALITY_FILE = os.path.join(DATA_DIR, "quality_results.json")
CHUNKS_DIR = os.path.join(DATA_DIR, "chunks")

# DEIN TTS SCRIPT
TTS_SCRIPT = os.path.join(BASE_DIR, "scripts", "hoerbuch_generator.py")

print("🔧 Starte Auto-Fix...\n")

# 1. JSON laden
if not os.path.exists(QUALITY_FILE):
    print("❌ Keine quality_results.json gefunden")
    exit()

with open(QUALITY_FILE, "r", encoding="utf-8") as f:
    data = json.load(f)

# 2. REGEN filtern
regen_files = [item["file"] for item in data if item["status"] == "REGEN"]

if not regen_files:
    print("✅ Keine fehlerhaften Chunks gefunden")
    exit()

print(f"🔴 {len(regen_files)} Chunks müssen neu generiert werden\n")

# 3. TEMP LISTE ERSTELLEN
temp_file = os.path.join(DATA_DIR, "regen_list.txt")

with open(temp_file, "w", encoding="utf-8") as f:
    for file in regen_files:
        f.write(file + "\n")

print("📄 Liste erstellt:", temp_file)

# 4. TTS SCRIPT AUFRUFEN
print("🚀 Starte Re-Generation...\n")

subprocess.run([
    "python",
    TTS_SCRIPT,
    "--input_folder", "data/chunks",
    "--output_dir", "data/audio"
])

print("\n✅ Auto-Fix fertig.")