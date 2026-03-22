import os
import re
from datetime import datetime

# -----------------------------
# Pfade robust machen
# -----------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(BASE_DIR, ".."))

INPUT_DIR = os.path.join(PROJECT_ROOT, "veredelt")
OUTPUT_DIR = os.path.join(PROJECT_ROOT, "tts_ready")

os.makedirs(OUTPUT_DIR, exist_ok=True)


# -----------------------------
# Logging
# -----------------------------
def log(msg):
    time = datetime.now().strftime("%H:%M:%S")
    print(f"[TTS_READY] [{time}] {msg}", flush=True)


# -----------------------------
# Regeln
# -----------------------------
def is_heading(line):
    line = line.strip()

    if not line:
        return False

    # kein Satzzeichen → Kandidat
    if not any(line.endswith(p) for p in [".", "!", "?"]):
        if len(line) < 120:
            return True

    # 1.1 / 2.3 etc.
    if re.match(r"^\d+(\.\d+)*", line):
        return True

    return False


def clean_line(line):
    line = line.strip()
    line = re.sub(r"_+", " ", line)
    line = line.replace("–", "-")
    return line


def split_long_sentences(line):
    parts = re.split(r",| und | aber ", line)

    if len(parts) > 1:
        return [p.strip() for p in parts if p.strip()]

    return [line]


def add_pause(level="medium"):
    if level == "long":
        return "...\n...\n"
    elif level == "short":
        return "...\n"
    else:
        return "...\n...\n"


# -----------------------------
# Verarbeitung
# -----------------------------
def process_file(input_path, output_path):
    with open(input_path, "r", encoding="utf-8") as f:
        lines = f.readlines()

    output_lines = []

    for line in lines:
        line = clean_line(line)

        if not line:
            continue

        if is_heading(line):
            output_lines.append(add_pause("long"))
            output_lines.append(line.upper())
            output_lines.append(add_pause("long"))
        else:
            sentences = split_long_sentences(line)

            for s in sentences:
                output_lines.append(s)
                output_lines.append(add_pause("short"))

    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(output_lines))


# -----------------------------
# Main
# -----------------------------
def main():
    log("===== START TTS READY BUILD =====")
    log(f"INPUT: {INPUT_DIR}")
    log(f"OUTPUT: {OUTPUT_DIR}")

    if not os.path.exists(INPUT_DIR):
        log("❌ INPUT_DIR existiert nicht")
        return

    files = sorted(os.listdir(INPUT_DIR))

    for i, file in enumerate(files, 1):
        if not file.endswith(".txt"):
            continue

        input_path = os.path.join(INPUT_DIR, file)
        output_path = os.path.join(OUTPUT_DIR, file)

        log(f"[{i}/{len(files)}] {file}")

        process_file(input_path, output_path)

    log("===== DONE =====")


if __name__ == "__main__":
    main()