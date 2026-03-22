# =====================================
# NAME: chunks_to_txt.py
# PURPOSE: Convert chunk JSON into TXT with context (chapter/sub/head)
# INPUT: output/chunks/*.json
# OUTPUT: output/tts_ready_txt/<book>/*.txt
# =====================================

import os
import json

# =========================
# CONFIG
# =========================
INPUT_DIR = "output/chunks"
OUTPUT_DIR = "output/tts_ready_txt"


# =====================================
# FUNCTION: main
# =====================================
def main():
    print("=== CHUNKS → TXT START ===")

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    files = sorted(os.listdir(INPUT_DIR))

    if not files:
        print("❌ Keine Dateien im input gefunden")
        return

    for file in files:
        if not file.endswith(".json"):
            continue

        input_path = os.path.join(INPUT_DIR, file)

        print(f"➡ Verarbeite: {file}")

        with open(input_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        base_name = file.replace(".json", "")
        book_folder = os.path.join(OUTPUT_DIR, base_name)
        os.makedirs(book_folder, exist_ok=True)

        chunks = data.get("chunks", [])

        if not chunks:
            print(f"⚠ Keine Chunks in {file}")
            continue

        # TRACKER → verhindert Wiederholung
        last_chapter = None
        last_sub = None

        created_files = 0

        for chunk in chunks:
            chunk_id = chunk.get("id")
            text = chunk.get("text", "").strip()

            if not text:
                continue

            # Kontext holen (falls vorhanden)
            chapter = chunk.get("chapter")
            sub = chunk.get("subchapter")
            head = chunk.get("headline")

            prefix = ""

            # Kapitel nur wenn neu
            if chapter and chapter != last_chapter:
                prefix += f"{chapter}. "
                last_chapter = chapter
                last_sub = None  # reset sub

            # Sub nur wenn neu
            if sub and sub != last_sub:
                prefix += f"{sub}. "
                last_sub = sub

            # Head optional (leicht, nicht zu oft)
            if head:
                prefix += f"{head}. "

            # FINAL TEXT
            full_text = (prefix + text).strip()

            filename = f"chunk_{chunk_id:04d}.txt"
            output_path = os.path.join(book_folder, filename)

            with open(output_path, "w", encoding="utf-8") as f:
                f.write(full_text)

            created_files += 1

        print(f"✔ {created_files} TXT Dateien erstellt")

    print("=== CHUNKS → TXT END ===")


# =====================================
# ENTRY POINT
# =====================================
if __name__ == "__main__":
    main()