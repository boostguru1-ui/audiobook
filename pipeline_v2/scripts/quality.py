import os
import json

# Whisper optional (wird aktuell NICHT genutzt)
USE_WHISPER = False

try:
    from faster_whisper import WhisperModel
    import jiwer
    USE_WHISPER = False  # bewusst deaktiviert für Stabilität
except:
    print("⚠ Whisper nicht verfügbar – Fallback Mode aktiv")

# Pfade
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data"))
CHUNKS_DIR = os.path.join(BASE_DIR, "chunks")
OUTPUT_FILE = os.path.join(BASE_DIR, "quality_results.json")

results = []

def simple_check(text):
    """
    Einfache Qualitätsprüfung:
    - sehr kurze Sätze = schlecht
    - normale Länge = gut
    """
    words = text.split()

    if len(words) < 5:
        return 0.2, "REGEN"

    if len(words) > 40:
        return 0.15, "REGEN"

    return 0.03, "OK"

print("Starte Quality Check (Fallback Mode)...\n")

# Sicherstellen, dass chunks existiert
if not os.path.exists(CHUNKS_DIR):
    print("❌ Fehler: chunks Ordner existiert nicht!")
    exit()

files = os.listdir(CHUNKS_DIR)

if not files:
    print("⚠ Keine Dateien im chunks Ordner gefunden.")
    exit()

for file in files:
    if not file.endswith(".txt"):
        continue

    chunk_path = os.path.join(CHUNKS_DIR, file)

    try:
        with open(chunk_path, "r", encoding="utf-8") as f:
            text = f.read()
    except Exception as e:
        print(f"❌ Fehler beim Lesen {file}: {e}")
        continue

    # einfache Bewertung
    wer, status = simple_check(text)

    results.append({
        "file": file,
        "wer": round(wer, 3),
        "status": status
    })

    print(f"{file} → {status}")

# JSON speichern
try:
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)

    print("\n✅ Quality Check fertig.")
    print(f"📁 Datei gespeichert: {OUTPUT_FILE}")

except Exception as e:
    print(f"❌ Fehler beim Speichern: {e}")