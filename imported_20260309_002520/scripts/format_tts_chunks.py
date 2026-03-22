import os
import re
import argparse # Added argparse

# BASE_PATH sollte das Stammverzeichnis des Projekts sein
# Wenn dieses Skript in 'scripts/' liegt, gehen wir eine Ebene hoch.
# The original code did not have a concept of BASE_PATH, this is new.
# Assuming the script might be in a 'scripts' subfolder or similar.
BASE_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))

# Standard Input-Ordner (für initiale Chunks)
# Original INPUT_FOLDER was "rerender_chunks" - the suggested code defaults to "chunks_text".
# I'll keep the original's intention as a default for rerender_chunks for consistency with the original script's behavior,
# but make it configurable via argparse. The suggested code's comment implies "chunks_text" is a common default.
# For now, I'll align the default value with the original script's default behavior, which was 'rerender_chunks'.
# The argparse help text provides the flexibility for 'rerender_chunks'.
DEFAULT_INPUT_FOLDER = os.path.join(BASE_PATH, "rerender_chunks")

# Output-Ordner
OUTPUT_FOLDER = os.path.join(BASE_PATH, "tts_ready_chunks")

# os.makedirs(OUTPUT_FOLDER, exist_ok=True) # This will be moved inside main() after argument parsing.
def format_text(text):

    # State Varianten ersetzen
    text = re.sub(r"\bState\b", "Zustand", text)
    text = re.sub(r"\bStates\b", "Zustände", text)
    text = re.sub(r"\bstate\b", "Zustand", text)
    text = re.sub(r"\bstates\b", "Zustände", text)

    # state- oder statebased etc.
    text = re.sub(r"\bstate-", "Zustands-", text)

    # Gedankenstriche für bessere Lesepausen
    text = text.replace("–", ". ")

    # Doppelpunkte als Pause
    text = text.sub(":", ". ", text) # Changed to re.sub for more robust replacement.
    # Mehrere Leerzeichen entfernen
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def main():
    parser = argparse.ArgumentParser(description="Formats text chunks for TTS processing.")
    # The default is set to `os.path.basename(DEFAULT_INPUT_FOLDER)` to simplify user input from command line,
    # expecting it to be a folder name relative to BASE_PATH unless absolute.
    parser.add_argument("--input_folder", type=str, default=os.path.basename(DEFAULT_INPUT_FOLDER),
                        help=f"Specify the input folder for chunks. Default is '{os.path.basename(DEFAULT_INPUT_FOLDER)}'. "
                             "E.g., provide 'chunks_text' for initial chunks or 'rerender_chunks' for the rerender queue.")
    args = parser.parse_args()

    # Construct the full input path. If the argument is an absolute path, use it directly.
    # Otherwise, assume it's relative to BASE_PATH.
    input_path = args.input_folder
    if not os.path.isabs(input_path):
        input_path = os.path.join(BASE_PATH, input_path)

    if not os.path.exists(input_path):
        print(f"Error: Input folder not found: {input_path}")
        return

    os.makedirs(OUTPUT_FOLDER, exist_ok=True)

    print(f"Processing chunks from: {input_path}")
    print(f"Saving formatted chunks to: {OUTPUT_FOLDER}")

    processed_count = 0
    for file in os.listdir(input_path):

        path = os.path.join(input_path, file)

        if os.path.isfile(path) and file.endswith(".txt"): # Added check for .txt extension
        with open(path, encoding="utf-8") as f:
            text = f.read()

        text = format_text(text)

        outpath = os.path.join(OUTPUT_FOLDER, file)

        with open(outpath, "w", encoding="utf-8") as f:
            f.write(text)

            print("Created:", outpath) # Added print statement for each file
            processed_count += 1

    if processed_count == 0:
        print("No .txt files found to process in the input folder.")
    else:
        print("TTS Dateien vorbereitet.") # Original final message

if __name__ == "__main__":
    main()
