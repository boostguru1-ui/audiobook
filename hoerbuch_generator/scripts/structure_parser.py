# =====================================
# NAME: structure_parser.py
# PURPOSE: Flexible parsing of TXT into structured JSON
# =====================================

import os
import json

INPUT_DIR = "output/cleaned"
OUTPUT_DIR = "output/structured"


def parse_file(filepath):
    with open(filepath, "r", encoding="utf-8-sig") as f:
        lines = f.readlines()

    structure = {"chapters": []}

    current_chapter = None
    current_sub = None
    current_head = None

    for i, line in enumerate(lines, start=1):
        line = line.strip()

        if not line:
            continue

        # KAPITEL
        if line.startswith("[KAPITEL]"):
            title = line.replace("[KAPITEL]", "").strip()

            current_chapter = {
                "title": title,
                "content": "",
                "subs": [],
                "heads": []
            }

            structure["chapters"].append(current_chapter)
            current_sub = None
            current_head = None

        # SUB
        elif line.startswith("[SUB]"):
            if current_chapter is None:
                current_chapter = {
                    "title": "Auto Kapitel",
                    "content": "",
                    "subs": [],
                    "heads": []
                }
                structure["chapters"].append(current_chapter)

            title = line.replace("[SUB]", "").strip()

            current_sub = {
                "title": title,
                "content": "",
                "heads": []
            }

            current_chapter["subs"].append(current_sub)
            current_head = None

        # HEAD
        elif line.startswith("[HEAD]"):
            title = line.replace("[HEAD]", "").strip()

            current_head = {
                "title": title,
                "content": ""
            }

            if current_sub:
                current_sub["heads"].append(current_head)
            elif current_chapter:
                current_chapter["heads"].append(current_head)
            else:
                current_chapter = {
                    "title": "Auto Kapitel",
                    "content": "",
                    "subs": [],
                    "heads": []
                }
                structure["chapters"].append(current_chapter)
                current_chapter["heads"].append(current_head)

        # CONTENT
        else:
            if current_head:
                current_head["content"] += line + " "
            elif current_sub:
                current_sub["content"] += line + " "
            elif current_chapter:
                current_chapter["content"] += line + " "
            else:
                current_chapter = {
                    "title": "Auto Kapitel",
                    "content": line + " ",
                    "subs": [],
                    "heads": []
                }
                structure["chapters"].append(current_chapter)

    return structure


def main():
    print("=== STRUCTURE PARSER START ===")

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    files = sorted(os.listdir(INPUT_DIR))

    for file in files:
        if not file.endswith(".txt"):
            continue

        input_path = os.path.join(INPUT_DIR, file)
        output_path = os.path.join(OUTPUT_DIR, file.replace(".txt", ".json"))

        print(f"➡ Verarbeite: {file}")

        try:
            data = parse_file(input_path)

            with open(output_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)

            print(f"✔ Gespeichert: {output_path}")

        except Exception as e:
            print(f"❌ Fehler: {e}")

    print("=== STRUCTURE PARSER END ===")


if __name__ == "__main__":
    main()