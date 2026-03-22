import json
from pathlib import Path

# =========================
# CONFIG
# =========================

BASE_DIR = Path(__file__).resolve().parent.parent
INPUT_FILE = BASE_DIR / "speech_data.json"

OUTPUT_BASE = BASE_DIR / "output"
OUTPUT_DIR = OUTPUT_BASE / "chunks"

MIN_SENTENCES = 3
MAX_SENTENCES = 8

# =========================
# PREPARE OUTPUT
# =========================

def prepare_output_dir():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # alte Chunks löschen
    for file in OUTPUT_DIR.glob("chunk_*.txt"):
        file.unlink()

# =========================
# BUILD CHUNKS (FIXED)
# =========================

def build_chunks(data):
    chunks = []
    current_chunk = []
    sentence_count = 0

    def flush_chunk():
        nonlocal sentence_count
        if current_chunk:
            chunks.append("\n".join(current_chunk).strip())
            current_chunk.clear()
            sentence_count = 0

    for block in data:
        block_type = block.get("type")

        # =========================
        # TITEL (IMMER IN CHUNK!)
        # =========================
        if block_type == "chapter":
            title = block.get("title", "").strip().upper()
            current_chunk.append(f"\n\n{title}.\n\n")

        elif block_type == "subchapter":
            title = block.get("title", "").strip()
            current_chunk.append(f"\n{title}.\n")

        elif block_type == "section":
            title = block.get("title", "").strip()
            current_chunk.append(f"{title}.\n")

        # =========================
        # TEXT (HIER PASSIERT CHUNKING)
        # =========================
        elif block_type == "text":
            sentences = block.get("sentences", [])

            for s in sentences:
                s = s.strip()

                if not s:
                    continue

                # Satz sauber beenden
                if not s.endswith((".", "!", "?")):
                    s += "."

                current_chunk.append(s)
                sentence_count += 1

                # MAX erreicht → chunk speichern
                if sentence_count >= MAX_SENTENCES:
                    flush_chunk()

            # MIN sichern (optional, aber gut)
            if sentence_count >= MIN_SENTENCES:
                flush_chunk()

    # letzten Rest speichern
    flush_chunk()

    return chunks

# =========================
# SAVE
# =========================

def save_chunks(chunks):
    for i, chunk in enumerate(chunks, start=1):
        filename = OUTPUT_DIR / f"chunk_{i:03}.txt"

        with open(filename, "w", encoding="utf-8") as f:
            f.write(chunk.strip())

    print(f"💾 {len(chunks)} Chunks gespeichert in: {OUTPUT_DIR}")

# =========================
# MAIN
# =========================

def main():

    if not INPUT_FILE.exists():
        print("❌ speech_data.json nicht gefunden!")
        return

    print("📂 Lade speech_data.json...")

    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    print("🧹 Bereite Output-Ordner vor...")
    prepare_output_dir()

    print("🧠 Baue Chunks...")
    chunks = build_chunks(data)

    print("💾 Speichere Chunks...")
    save_chunks(chunks)

    print("\n✅ Fertig!")

if __name__ == "__main__":
    main()