import json
import re
from pathlib import Path

# =========================
# CONFIG
# =========================

BASE_DIR = Path(__file__).resolve().parent.parent

def get_input_file():
    if (BASE_DIR / "audiobook_data_fixed.json").exists():
        return BASE_DIR / "audiobook_data_fixed.json"
    elif (BASE_DIR / "audiobook_data.json").exists():
        return BASE_DIR / "audiobook_data.json"
    else:
        return None

OUTPUT_FILE = BASE_DIR / "speech_data.json"

# =========================
# SPECIAL CHAPTER NAMES
# =========================

SPECIAL_CHAPTERS = [
    "einleitung",
    "epilog",
    "prolog",
    "vorwort",
    "nachwort"
]

# =========================
# STEP 1: CLEAN JSON
# =========================

def clean_json(data):
    cleaned = []

    for block in data:
        title = block.get("title", "").strip()
        content = block.get("content", "").strip()
        block_id = block.get("block_id")

        # Entferne Tags
        title = (
            title.replace("[Kapitel]", "")
            .replace("[Sub]", "")
            .replace("[Head]", "")
            .strip()
        )

        # Titel-Block
        if title and not content:
            cleaned.append({
                "title": title,
                "content": "",
                "block_id": block_id
            })

        # Content-Block
        elif content:
            cleaned.append({
                "title": "",
                "content": content,
                "block_id": block_id
            })

    return cleaned


# =========================
# STEP 2: TYPE DETECTION
# =========================

def detect_type(title, content):
    title_clean = title.strip().lower()

    if title and not content:

        # Kapitel (z.B. "1 Titel" oder Einleitung/Epilog)
        if (
            re.match(r'^\d+\s', title)
            or title_clean in SPECIAL_CHAPTERS
        ):
            return "chapter", 1

        # Unterkapitel (z.B. 1.2)
        elif re.match(r'^\d+\.\d+', title):
            return "subchapter", 2

        # Section innerhalb Unterkapitel
        else:
            return "section", 3

    return "text", None


# =========================
# STEP 3: SENTENCE SPLIT
# =========================

def split_sentences(text):
    text = text.replace("\n", " ").strip()

    # bessere Trennung
    sentences = re.split(r'(?<=[.!?])\s+', text)

    return [s.strip() for s in sentences if s.strip()]


# =========================
# STEP 4: BUILD STRUCTURE
# =========================

def build_structure(data):
    output = []
    current_level = 1  # Default

    for block in data:
        title = block.get("title", "").strip()
        content = block.get("content", "").strip()

        block_type, level = detect_type(title, content)

        # Titel-Block
        if block_type != "text":
            current_level = level

            output.append({
                "type": block_type,
                "level": level,
                "title": title
            })

        # Content-Block
        if content:
            sentences = split_sentences(content)

            output.append({
                "type": "text",
                "level": current_level,
                "block_id": block.get("block_id"),
                "sentences": sentences
            })

    return output


# =========================
# MAIN
# =========================

def main():
    input_file = get_input_file()

    if not input_file:
        print("❌ Keine Input-Datei gefunden!")
        print("→ audiobook_data.json oder audiobook_data_fixed.json fehlt")
        return

    print(f"📂 Lade: {input_file.name}")

    with open(input_file, "r", encoding="utf-8") as f:
        raw_data = json.load(f)

    print("🧹 Bereinige JSON...")
    cleaned_data = clean_json(raw_data)

    print("🧠 Baue Struktur...")
    structured_data = build_structure(cleaned_data)

    print("💾 Speichere Ergebnis...")
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(structured_data, f, ensure_ascii=False, indent=2)

    print("\n✅ Fertig!")
    print(f"→ Output: {OUTPUT_FILE.name}")


if __name__ == "__main__":
    main()