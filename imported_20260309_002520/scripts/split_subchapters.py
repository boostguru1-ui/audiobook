import os
import re
import argparse

def clean_name(text):
    text = re.sub(r"[^\w\s-]", "_", text)
    return text.strip().replace(" ", "_")

def process_single_file(file_path, output_dir):
    if not file_path.endswith(".txt"): return
    chapter_name = os.path.basename(file_path).replace(".txt", "")
    os.makedirs(output_dir, exist_ok=True)
    
    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read().split("\n")

    sub_count, current_text, sub_title = 0, [], "Einleitung"
    
    for line in content:
        if re.match(r'^\d+\.\d+', line.strip()):
            save_sub(current_text, chapter_name, sub_count, sub_title, output_dir)
            sub_count += 1
            sub_title, current_text = line.strip(), []
        else:
            current_text.append(line)
    save_sub(current_text, chapter_name, sub_count, sub_title, output_dir)

def save_sub(content, chap_name, count, title, out_dir):
    if not content: return
    fname = f"{chap_name}_sub_{count:02d}_{clean_name(title)[:30]}.txt"
    with open(os.path.join(out_dir, fname), "w", encoding="utf-8") as f:
        f.write("\n".join(content))
    print(f"SUCCESS: Gespeichert {fname}")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=str)
    parser.add_argument("--output", type=str)
    args, _ = parser.parse_known_args()

    # Logik für Datei oder Ordner
    target_out = args.output if args.output else "subchapters_output"
    
    if os.path.isfile(args.input):
        process_single_file(args.input, target_out)
    elif os.path.isdir(args.input):
        for f in os.listdir(args.input):
            process_single_file(os.path.join(args.input, f), target_out)
    
    print("DONE: Verarbeitung abgeschlossen.")

if __name__ == "__main__":
    main()