import json
import os

INPUT_FILE = "audiobook_data.json"
OUTPUT_FILE = "audiobook_data_fixed.json"

def fix_json():
    if not os.path.exists(INPUT_FILE):
        print(f"Fehler: {INPUT_FILE} nicht gefunden!")
        return

    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    fixed_data = []
    
    for block in data:
        title = block.get("title", "").strip()
        content = block.get("content", "").strip()
        block_id = block.get("block_id")

        # LOGIK 1: Es ist eine Überschrift (Struktur-Block)
        # Wir erkennen das an deinen Tags oder wenn der Content extrem kurz/leer ist
        if any(tag in title for tag in ["[Kapitel]", "[Sub]", "[Head]"]) or not content:
            # Titel säubern (Klammern weg)
            clean_title = title.replace("[Kapitel]", "").replace("[Sub]", "").replace("[Head]", "").strip()
            fixed_data.append({
                "title": clean_title,
                "content": "",
                "block_id": block_id
            })
        
        # LOGIK 2: Es ist Fließtext (Inhalts-Block)
        else:
            fixed_data.append({
                "title": "",
                "content": content,
                "block_id": block_id
            })

    # Speichern der sauberen Datei
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(fixed_data, f, ensure_ascii=False, indent=4)
    
    print(f"Fertig! {len(fixed_data)} Blöcke wurden bereinigt.")
    print(f"Die saubere Datei liegt hier: {OUTPUT_FILE}")

if __name__ == "__main__":
    fix_json()