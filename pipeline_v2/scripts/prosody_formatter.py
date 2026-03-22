"""
========================================================
PROSODY FORMATTER
========================================================

Ziel:
Text für natürlich klingende TTS vorbereiten

Funktionen:
- Pausen einbauen
- Rhythmus erzeugen
- Aufzählungen verbessern
- Lesefluss optimieren

WICHTIG:
→ verändert NICHT den Inhalt
→ nur Sprechbarkeit

========================================================
"""

import os
import re

INPUT_DIR = "output/chunks"
OUTPUT_DIR = "output/prosody"

os.makedirs(OUTPUT_DIR, exist_ok=True)


def apply_prosody(text: str) -> str:
    """
    Kernfunktion für Sprech-Optimierung
    """

    # ----------------------------------
    # 1. Lange Sätze → Atempausen
    # ----------------------------------
    text = re.sub(r",\s*", "... ", text)

    # ----------------------------------
    # 2. Gedankenpausen verstärken
    # ----------------------------------
    text = text.replace(" - ", "... ")
    text = text.replace("–", "... ")

    # ----------------------------------
    # 3. Aufzählungen verbessern
    # ----------------------------------
    text = re.sub(r"\bund\b", "... und", text)

    # ----------------------------------
    # 4. Punkt → leichte Pause
    # ----------------------------------
    text = re.sub(r"\.\s*", "... ", text)

    # ----------------------------------
    # 5. Doppelpunkt → stärkere Pause
    # ----------------------------------
    text = re.sub(r":\s*", "... ", text)

    # ----------------------------------
    # 6. Mehrfachpunkte bereinigen
    # ----------------------------------
    text = re.sub(r"\.\.\.+", "...", text)

    return text.strip()


def process_files():
    print("=== PROSODY FORMATTER START ===")

    files = sorted(os.listdir(INPUT_DIR))

    for file in files:
        if not file.endswith(".txt"):
            continue

        in_path = os.path.join(INPUT_DIR, file)
        out_path = os.path.join(OUTPUT_DIR, file)

        with open(in_path, "r", encoding="utf-8") as f:
            text = f.read()

        processed = apply_prosody(text)

        with open(out_path, "w", encoding="utf-8") as f:
            f.write(processed)

        print(f"✔ verarbeitet: {file}")

    print("=== PROSODY FORMATTER END ===")


if __name__ == "__main__":
    process_files()