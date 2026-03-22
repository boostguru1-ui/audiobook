# =====================================
# NAME: chunker.py
# PURPOSE: Create dynamic chunks WITH structure context
# =====================================

import os
import json
import re

INPUT_DIR = "output/structured"
OUTPUT_DIR = "output/chunks"

MAX_CHARS = 600
MIN_CHARS = 200


# =====================================
# SENTENCE SPLIT
# =====================================
def split_sentences(text):
    sentences = re.split(r'(?<=[.!?])\s+', text)
    return [s.strip() for s in sentences if s.strip()]


# =====================================
# BUILD CHUNKS
# =====================================
def build_chunks(sentences):
    chunks = []
    current = ""

    for sentence in sentences:
        if len(current) + len(sentence) < MAX_CHARS:
            current += sentence + " "
        else:
            if len(current) > MIN_CHARS:
                chunks.append(current.strip())
                current = sentence + " "
            else:
                current += sentence + " "

    if current.strip():
        chunks.append(current.strip())

    return chunks


# =====================================
# EXTRACT WITH CONTEXT
# =====================================
def extract_with_context(data):
    result = []

    for chapter in data.get("chapters", []):
        chapter_title = chapter.get("title", "")

        # Kapitel Text
        if chapter.get("content"):
            result.append({
                "text": chapter["content"],
                "chapter": chapter_title,
                "subchapter": None,
                "headline": None
            })

        # Heads direkt im Kapitel
        for head in chapter.get("heads", []):
            result.append({
                "text": head.get("content", ""),
                "chapter": chapter_title,
                "subchapter": None,
                "headline": head.get("title")
            })

        # Sub Kapitel
        for sub in chapter.get("subs", []):
            sub_title = sub.get("title", "")

            if sub.get("content"):
                result.append({
                    "text": sub["content"],
                    "chapter": chapter_title,
                    "subchapter": sub_title,
                    "headline": None
                })

            # Heads im Sub
            for head in sub.get("heads", []):
                result.append({
                    "text": head.get("content", ""),
                    "chapter": chapter_title,
                    "subchapter": sub_title,
                    "headline": head.get("title")
                })

    return result


# =====================================
# MAIN
# =====================================
def main():
    print("=== CHUNKER START ===")

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    files = sorted(os.listdir(INPUT_DIR))

    for file in files:
        if not file.endswith(".json"):
            continue

        input_path = os.path.join(INPUT_DIR, file)
        output_path = os.path.join(OUTPUT_DIR, file)

        print(f"➡ Verarbeite: {file}")

        with open(input_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        structured_blocks = extract_with_context(data)

        all_chunks = []
        chunk_id = 1

        for block in structured_blocks:
            text = block["text"]
            sentences = split_sentences(text)
            chunks = build_chunks(sentences)

            for c in chunks:
                all_chunks.append({
                    "id": chunk_id,
                    "text": c,
                    "chapter": block["chapter"],
                    "subchapter": block["subchapter"],
                    "headline": block["headline"]
                })
                chunk_id += 1

        with open(output_path, "w", encoding="utf-8") as f:
            json.dump({
                "source": file,
                "total_chunks": len(all_chunks),
                "chunks": all_chunks
            }, f, indent=2, ensure_ascii=False)

        print(f"✔ {len(all_chunks)} Chunks gespeichert")

    print("=== CHUNKER END ===")


if __name__ == "__main__":
    main()