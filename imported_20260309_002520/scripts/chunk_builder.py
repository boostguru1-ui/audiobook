import os
import re
import argparse

def clean_name(text):
    """Säubert Namen gründlich für Windows-Dateisysteme."""
    if not text: return "Unbenannt"
    text = text.replace("\t", "_").replace("\n", "").replace("\r", "")
    text = re.sub(r"[^\w\s-]", "_", text)
    text = text.strip().replace(" ", "_")
    text = re.sub(r"__+", "_", text)
    return text.strip("_")

def is_subchapter_start(line):
    """Erkennt 1.1 Muster oder kurze, alleinstehende Überschriftenzeilen."""
    line = line.strip()
    if not line: return False
    
    # Erkennt 1.1, 2.4 etc.
    if re.match(r'^\d+\.\d+', line):
        return True
    
    # Erkennt Überschriften: Kurz (unter 60 Zeichen), kein Punkt am Ende, kein Komma
    if len(line) < 60 and not line.endswith(('.', ':', '?', '!')) and ',' not in line:
        return True
        
    return False

def split_into_sentences(text):
    """Teilt Text in einzelne Sätze auf."""
    sentences = re.split(r'(?<=[.!?]) +', text.strip())
    return [s.strip() for s in sentences if s.strip()]

def process_file(file_path, output_dir):
    if not os.path.exists(file_path): return
    
    with open(file_path, "r", encoding="utf-8") as f:
        lines = f.readlines()

    raw_filename_title = os.path.basename(file_path).replace(".txt", "")
    chunks = []
    current_content = []
    current_sub_title = "Einleitung"

    for line in lines:
        clean_line = line.strip()
        if not clean_line: continue
            
        # Filter für technische Dateinamen-Reste
        if (clean_line == raw_filename_title or 
            clean_line.replace(" ", "_") == raw_filename_title):
            continue

        # Trennung bei Unterkapiteln ODER erkannten Überschriften
        if is_subchapter_start(clean_line):
            if current_content:
                chunks.append((current_sub_title, " ".join(current_content)))
            current_sub_title = clean_line
            current_content = []
        else:
            current_content.append(clean_line)
    
    if current_content:
        chunks.append((current_sub_title, " ".join(current_content)))

    os.makedirs(output_dir, exist_ok=True)
    
    for i, (sub_title, content) in enumerate(chunks):
        # Sortier-Präfix erstellen
        match = re.match(r'^(\d+\.\d+)', sub_title)
        sort_prefix = match.group(1).replace(".", "_") if match else f"9_9_{i:03d}"

        safe_sub = clean_name(sub_title)[:40]
        filename = f"{sort_prefix}__chunk_{i+1:03d}_{safe_sub}.txt"
        full_path = os.path.normpath(os.path.join(output_dir, filename))
        
        sentences = split_into_sentences(content)
        
        try:
            with open(full_path, "w", encoding="utf-8") as f:
                # Schreibt den Titel/Überschrift als erste Zeile
                f.write(f"{sub_title}\n\n")
                # Jeden Satz in eine neue Zeile
                f.write("\n".join(sentences))
            print(f"SUCCESS: Erstellt {filename}")
        except OSError as e:
            print(f"ERROR: {filename} fehlgeschlagen: {e}")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=str)
    parser.add_argument("--output", type=str)
    args, _ = parser.parse_known_args()

    if not args.input or not os.path.exists(args.input):
        print("ERROR: Kein gültiger Input.")
        return

    output_path = args.output if args.output else "chunks_output"

    if os.path.isfile(args.input):
        process_file(args.input, output_path)
    elif os.path.isdir(args.input):
        for file in sorted(os.listdir(args.input)):
            if file.endswith(".txt"):
                process_file(os.path.join(args.input, file), output_path)
    print("DONE: Alle Überschriften und Unterkapitel wurden in Chunks zerlegt.")

if __name__ == "__main__":
    main()