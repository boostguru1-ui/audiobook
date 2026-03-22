import os
import re
import argparse

def clean_text_body(text):
    """Entfernt technische Fragmente wie 'chunk 001' oder Nummernsalat."""
    # Entfernt Zeilen oder Fragmente wie "0 0 000" oder "chunk 001"
    text = re.sub(r'\d+\s+\d+\s+\d+', '', text)
    text = re.sub(r'(?i)chunk\s+\d+', '', text)
    # Mehrfache Leerzeichen und Zeilenumbrüche glätten
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

def split_into_sentences(text):
    """Teilt Text in Sätze auf (. ! ?)."""
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())
    return [s for s in sentences if s.strip()]

def process_file(file_path, output_dir, sentences_per_chunk=3):
    if not file_path.endswith(".txt"): return
    
    # Wir nehmen den sauberen Namen nur für den TTS-Header (optional)
    # Falls du GAR KEINEN Namen im Audio willst, setzen wir clean_title = ""
    clean_title = os.path.basename(file_path).replace(".txt", "")
    clean_title = re.sub(r'^\d+|_|sub\d+|part\d+', ' ', clean_title).strip()
    
    with open(file_path, "r", encoding="utf-8") as f:
        lines = f.readlines()

    if not lines: return

    # DIE LÖSUNG: Wir überspringen die erste Zeile (Index 0), 
    # da dort der "0 0 000 chunk"-Header steht.
    actual_content = " ".join(lines[1:]) 
    
    # Restlichen Text von technischem Müll säubern
    cleaned_text = clean_text_body(actual_content)
    all_sentences = split_into_sentences(cleaned_text)
    
    chunks = [all_sentences[i:i + sentences_per_chunk] for i in range(0, len(all_sentences), sentences_per_chunk)]

    os.makedirs(output_dir, exist_ok=True)
    base_name = os.path.basename(file_path).replace(".txt", "")

    for i, sentence_group in enumerate(chunks):
        chunk_text = " ".join(sentence_group)
        filename = f"{base_name}_part_{i+1:03d}.txt"
        
        with open(os.path.join(output_dir, filename), "w", encoding="utf-8") as f:
            # Wenn du die Kapitelüberschrift im Audio hören willst, lass die nächste Zeile drin.
            # Wenn die KI SOFORT mit dem Text anfangen soll, lösche f.write(f"{clean_title}\n\n").
            f.write(f"{clean_title}\n\n")
            f.write(chunk_text)
            
        print(f"SUCCESS: {filename} ohne technische Header erstellt.")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=str)
    parser.add_argument("--output", type=str)
    parser.add_argument("--count", type=int, default=3)
    args, _ = parser.parse_known_args()

    if not args.input or not os.path.exists(args.input):
        print("ERROR: Pfad ungültig.")
        return

    target_out = args.output if args.output else "sentence_chunks"
    sentence_limit = args.count if args.count > 0 else 3

    if os.path.isdir(args.input):
        for f in os.listdir(args.input):
            process_file(os.path.join(args.input, f), target_out, sentence_limit)
    else:
        process_file(args.input, target_out, sentence_limit)
    
    print("DONE: Alle Chunks sind jetzt sauber.")

if __name__ == "__main__":
    main()