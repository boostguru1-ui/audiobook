import json
import os
import shutil

INPUT_FILE = "input/speech_data.json"
OUTPUT_DIR = "tts_ready_chunks"

MAX_WORDS = 400  # nur Sicherheitslimit


def ensure_clean_dir(path):
    if os.path.exists(path):
        shutil.rmtree(path)
    os.makedirs(path)


def is_heading(sentences):
    return len(sentences) == 1 and len(sentences[0].split()) < 12


def format_chapter(title):
    return f"Kapitel {title}"


def save_chunk(buffer, index):
    # echte Inhalte prüfen (keine reinen Titel)
    real_content = [line for line in buffer if len(line.split()) > 3]

    # ❌ nichts speichern
    if len(real_content) == 0:
        return index, buffer

    # ❌ zu klein → NICHT speichern (z. B. einzelner Satz)
    if len(real_content) < 3:
        return index, buffer

    text = "\n".join(buffer)

    filename = f"{index:04d}.txt"
    path = os.path.join(OUTPUT_DIR, filename)

    with open(path, "w", encoding="utf-8") as f:
        f.write(text)

    return index + 1, []


def process(data):
    chapter_title = ""
    subchapter_title = ""

    buffer = []
    word_count = 0
    index = 1

    for item in data:

        # 🔹 Kapitel
        if item["type"] == "chapter":

            index, buffer = save_chunk(buffer, index)

            chapter_title = format_chapter(item["title"])
            subchapter_title = ""

            buffer = []
            word_count = 0

            buffer.append(f"{chapter_title}.\n")

        # 🔹 Subchapter / Section
        elif item["type"] in ["subchapter", "section"]:

            index, buffer = save_chunk(buffer, index)

            subchapter_title = item["title"]

            buffer = []
            word_count = 0

            buffer.append(f"{subchapter_title}.\n")

        # 🔹 Text
        elif item["type"] == "text":

            sentences = item["sentences"]

            # 🔥 Überschrift
            if is_heading(sentences):

                index, buffer = save_chunk(buffer, index)

                buffer = []
                word_count = 0

                buffer.append(f"{sentences[0]}.\n")
                continue

            for sentence in sentences:
                buffer.append(sentence)
                word_count += len(sentence.split())

            # 🔥 nur splitten wenn wirklich groß
            if word_count > MAX_WORDS:
                index, buffer = save_chunk(buffer, index)
                word_count = 0

    # 🔹 Rest am Ende speichern (ohne Mini-Chunk Problem)
    if len(buffer) > 0:
        text = "\n".join(buffer)

        filename = f"{index:04d}.txt"
        path = os.path.join(OUTPUT_DIR, filename)

        with open(path, "w", encoding="utf-8") as f:
            f.write(text)


def main():
    ensure_clean_dir(OUTPUT_DIR)

    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    process(data)
    print("✅ FINAL: perfekte semantische TTS-Chunks")


if __name__ == "__main__":
    main()