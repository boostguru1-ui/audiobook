# =====================================
# NAME: text_cleaner.py
# PURPOSE:
#   Bereinigt Textdateien (TXT) für die Pipeline
#   + optional Analyse der Struktur ([KAPITEL], [SUB], [HEAD])
#
# INPUT:
#   input/raw_text/*.txt
#
# OUTPUT:
#   output/cleaned/*.txt
#   optional: report.json
#
# DEPENDENCIES:
#   ftfy
# =====================================


# =====================================
# 📦 IMPORTS
# =====================================

import os
import re
import json
import argparse
try:
    from ftfy import fix_text
except ImportError:
    def fix_text(text):
        return text

# =====================================
# ⚙️ CONFIG (leicht anpassbar)
# =====================================

INPUT_DIR = "input/raw_text"
OUTPUT_DIR = "output/cleaned"
REPORT_FILE = "output/cleaned/report.json"

MAX_EMPTY_LINES = 2


# =====================================
# 🧹 CLEANING BLOCK
# → diesen Block kannst du später erweitern oder ersetzen
# =====================================

def clean_text(text):
    """
    Haupt-Cleaning Funktion
    """

    # 1. Encoding fix (sehr wichtig!)
    text = fix_text(text)

    # 2. Tabs entfernen
    text = text.replace("\t", " ")

    # 3. Mehrfache Leerzeichen reduzieren
    text = re.sub(r"[ ]{2,}", " ", text)

    # 4. Sonderzeichen entfernen (OCR Müll)
    text = re.sub(r"[�|]", "", text)

    # 5. Zeilen säubern (Whitespace trimmen)
    lines = [line.strip() for line in text.split("\n")]

    # 6. Leere Zeilen reduzieren
    cleaned_lines = []
    empty_count = 0

    for line in lines:
        if line == "":
            empty_count += 1
            if empty_count <= MAX_EMPTY_LINES:
                cleaned_lines.append(line)
        else:
            empty_count = 0
            cleaned_lines.append(line)

    text = "\n".join(cleaned_lines)

    return text


# =====================================
# 🔍 ANALYSE BLOCK
# → zählt Struktur-Elemente (deine Tags)
# =====================================

def analyze_text(text):
    """
    Analysiert Struktur anhand deiner Tags
    """

    kapitel = len(re.findall(r"\[KAPITEL\]", text))
    sub = len(re.findall(r"\[SUB\]", text))
    head = len(re.findall(r"\[HEAD\]", text))

    return {
        "kapitel": kapitel,
        "sub": sub,
        "head": head
    }


# =====================================
# 📄 FILE PROCESSING
# → verarbeitet einzelne Datei
# =====================================

def process_file(filepath, mode):
    """
    Verarbeitet eine einzelne Datei
    """

    with open(filepath, "r", encoding="utf-8") as f:
        text = f.read()

    result = {}

    # ANALYSE (immer möglich)
    analysis = analyze_text(text)
    result["analysis"] = analysis

    # CLEANING (nur im clean mode)
    if mode == "clean":
        cleaned = clean_text(text)
        result["cleaned_text"] = cleaned

    return result


# =====================================
# 💾 SAVE OUTPUT
# =====================================

def save_cleaned_text(filename, text):
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    output_path = os.path.join(OUTPUT_DIR, filename)

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(text)


# =====================================
# 📊 REPORT SAVE
# =====================================

def save_report(report_data):
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    with open(REPORT_FILE, "w", encoding="utf-8") as f:
        json.dump(report_data, f, indent=4, ensure_ascii=False)


# =====================================
# 🚀 MAIN PIPELINE
# =====================================

def main(mode):
    print("=== TEXT CLEANER START ===")

    if not os.path.exists(INPUT_DIR):
        print(f"❌ Input Ordner fehlt: {INPUT_DIR}")
        return

    files = [f for f in os.listdir(INPUT_DIR) if f.endswith(".txt")]

    if not files:
        print("❌ Keine TXT Dateien gefunden")
        return

    full_report = {}

    for file in files:
        print(f"\n➡ Verarbeite: {file}")

        filepath = os.path.join(INPUT_DIR, file)

        result = process_file(filepath, mode)

        # REPORT sammeln
        full_report[file] = result["analysis"]

        # CLEAN speichern
        if mode == "clean":
            save_cleaned_text(file, result["cleaned_text"])
            print("✅ Cleaned gespeichert")

        # ANALYSE anzeigen
        a = result["analysis"]
        print(f"   Kapitel: {a['kapitel']}")
        print(f"   Sub:     {a['sub']}")
        print(f"   Head:    {a['head']}")

    # REPORT speichern
    save_report(full_report)

    print("\n=== DONE ===")


# =====================================
# 🧭 CLI ENTRY
# =====================================

if __name__ == "__main__":
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--mode",
        choices=["clean", "analyze"],
        required=True,
        help="Modus wählen"
    )

    args = parser.parse_args()

    main(args.mode)