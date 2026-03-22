import os
from pathlib import Path

INPUT_DIR = "tts_ready_chunks"
OUTPUT_DIR = "output/audio"

STYLE_PROMPT = "ruhiger Erzähler, warm, kontrolliert, gleichmäßiger Ton, leichte natürliche Betonung"

# 👉 IMPORT ANPASSEN je nach deinem Setup
from qwen_tts.inference.qwen3_tts_model import Qwen3TTSModel


def ensure_dir(path):
    if not os.path.exists(path):
        os.makedirs(path)


def main():
    ensure_dir(OUTPUT_DIR)

    print("🔊 Lade TTS Modell...")
    model = Qwen3TTSModel.from_pretrained(
        "Qwen/Qwen3-TTS",
        device="cuda"
    )

    files = sorted(Path(INPUT_DIR).glob("*.txt"))

    for i, file in enumerate(files):
        print(f"🎧 Verarbeite {file.name}")

        with open(file, "r", encoding="utf-8") as f:
            text = f.read()

        output_path = os.path.join(OUTPUT_DIR, f"{i:04d}.wav")

        model.tts(
            text=text,
            output_path=output_path,
            prompt=STYLE_PROMPT
        )

    print("✅ Alle Audios erstellt!")


if __name__ == "__main__":
    main()