print("ICH BIN IMPORTED PROJECT")

import os
import argparse
from docx import Document

# Standardpfade für deine AI-Schmiede
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
DEFAULT_INPUT_DIR = os.path.join(BASE_DIR, "manuskript_input")
DEFAULT_OUTPUT_DIR = os.path.join(BASE_DIR, "chapter_text")

def clean_filename(text):
    return "".join(c for c in text if c.isalnum() or c == "_")

def save_chapter(number, title, content, output_dir):
    if not content: return
    os.makedirs(output_dir, exist_ok=True)
    
    # Der Dateiname bleibt sauber für das System
    filename = f"{number:02d}_{clean_filename(title)}.txt"
    
    with open(os.path.join(output_dir, filename), "w", encoding="utf-8") as f:
        # HIER schreiben wir zuerst die Überschrift (title) 
        # und dann zwei Zeilenumbrüche vor den restlichen Text
        f.write(f"{title}\n\n") 
        f.write("\n\n".join(content))
        
    print(f"SUCCESS: Gespeichert: {filename}")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=str)
    parser.add_argument("--output", type=str)
    args, unknown = parser.parse_known_args() 

    input_path = args.input if args.input else os.path.join(DEFAULT_INPUT_DIR, "erfolg.docx")
    output_path = args.output if args.output else DEFAULT_OUTPUT_DIR

    print(f"Lese Datei: {input_path}")
    
    try:
        doc = Document(input_path)
        chapter_num, title, content = 0, "Einleitung", []

        for p in doc.paragraphs:
            if not p.text.strip(): continue
            if p.style.name.startswith("Heading 1"):
                save_chapter(chapter_num, title, content, output_path)
                chapter_num += 1
                title, content = p.text, [p.text]
            else:
                content.append(p.text)
        save_chapter(chapter_num, title, content, output_path)
        
        # Geändert: Normaler Text statt Emoji
        print("SUCCESS: Kapitel-Extraktion beendet.") 
    except Exception as e:
        # Geändert: Normaler Text statt Emoji
        print(f"ERROR: Fehler bei der Extraktion: {str(e)}")

if __name__ == "__main__":
    main()