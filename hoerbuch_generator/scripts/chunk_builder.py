import os
import re
import argparse
import logging
import sys
from pathlib import Path # Für Path.glob

# =========================
# KONFIGURATION
# =========================
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
DEFAULT_INPUT_DIR = os.path.join(BASE_DIR, "veredelt_output")
DEFAULT_OUTPUT_DIR = os.path.join(BASE_DIR, "tts_chunks")
DEFAULT_SENTENCES_PER_CHUNK = 3

# Logging-Setup (bleibt für Kommandozeilen-Aufruf und direkte Skriptausführung)
log_file_path = os.path.join(BASE_DIR, "logs", "sentence_chunker.log")
os.makedirs(os.path.dirname(log_file_path), exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file_path),
        logging.StreamHandler(sys.stdout) # Auch auf Konsole ausgeben
    ]
)

# =========================
# HELPER-FUNKTIONEN
# =========================
def _clean_text_body(text):
    """Entfernt technische Fragmente wie 'chunk 001' oder Nummernsalat."""
    text = re.sub(r'\d+\s+\d+\s+\d+', '', text)
    text = re.sub(r'(?i)chunk\s+\d+', '', text)
    text = re.sub(r'\s+', ' ', text) # Mehrfache Leerzeichen glätten
    return text.strip()

def _split_into_sentences(text):
    """Teilt Text in Sätze auf (. ! ?)."""
    # Verwendet einen Lookbehind, um das Satzzeichen zu erhalten und Leerzeichen danach zu splitten
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())
    # Filtere leere Strings, die durch Split am Ende entstehen können
    return [s for s in sentences if s.strip()]

# =========================
# HAUPT-VERARBEITUNGS-FUNKTION (für API-Aufrufe)
# =========================
def chunk_sentences_api(
    input_path: str, # Kann Datei oder Ordner sein
    output_dir: str = DEFAULT_OUTPUT_DIR,
    sentences_per_chunk: int = DEFAULT_SENTENCES_PER_CHUNK,
    progress_callback=None, # Callback-Funktion für Status-Updates
    job_id=None
):
    """
    Teilt Textdateien in kleinere Chunks basierend auf Sätzen auf.
    Für API/GUI-Integration.
    """
    logging.info(f"🚀 Starte Satz-Chunking für: {input_path}")
    if progress_callback:
        progress_callback(0, 1, f"Starte Satz-Chunking für: {os.path.basename(input_path)}", "info", None, job_id)

    # Pfad-Auflösung
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.abspath(os.path.join(script_dir, '..'))

    def _resolve_path_api(arg_path, default_base=project_root):
        if os.path.isabs(arg_path):
            return arg_path
        else:
            return os.path.abspath(os.path.join(default_base, arg_path))

    input_path_full = _resolve_path_api(input_path, default_base=project_root)
    output_dir_full = _resolve_path_api(output_dir, default_base=project_root)

    if not os.path.exists(input_path_full):
        message = f"ERROR: Input-Pfad nicht gefunden: {input_path_full}"
        logging.error(message)
        if progress_callback:
            progress_callback(0, 1, message, "error", None, job_id)
        return {"status": "error", "message": message}
    
    os.makedirs(output_dir_full, exist_ok=True)
    logging.info(f"Output-Ordner für Chunks: {output_dir_full}")

    # Dateien finden
    files_to_process = []
    if os.path.isfile(input_path_full) and input_path_full.endswith(".txt"):
        files_to_process.append(Path(input_path_full))
    elif os.path.isdir(input_path_full):
        files_to_process.extend(sorted(Path(input_path_full).glob("*.txt")))
    
    if not files_to_process:
        message = f"WARNUNG: Keine .txt Dateien im Input gefunden: {input_path_full}"
        logging.warning(message)
        if progress_callback:
            progress_callback(0, 1, message, "warning", None, job_id)
        return {"status": "warning", "message": message}

    total_files = len(files_to_process)
    processed_files_count = 0
    total_chunks_created = 0

    if progress_callback:
        progress_callback(0, total_files, f"Starte Chunking von {total_files} Dateien...", "info", None, job_id)

    for i, file_path in enumerate(files_to_process):
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                lines = f.readlines()
            
            if not lines: 
                logging.warning(f"WARNUNG: Datei {file_path.name} ist leer. Überspringe.")
                if progress_callback:
                    progress_callback(i + 1, total_files, f"Datei {file_path.name} ist leer. Überspringe.", "warning", file_path.name, job_id)
                continue

            # In deinem Original-Skript wird die erste Zeile übersprungen.
            # Wenn du erwartest, dass der "0 0 000 chunk"-Header dort ist, beibehalten.
            # Wenn es eine Kapitelüberschrift ist, die du behalten willst, anpassen.
            # Für die Kapiteltexte von prepare_manuscript.py sollte die erste Zeile der Titel sein.
            # Wir behalten sie hier, da _clean_text_body darauf ausgelegt ist, solche Header zu entfernen.
            raw_content = " ".join(lines) # Alle Zeilen lesen
            
            # Text von technischem Müll säubern
            cleaned_text = _clean_text_body(raw_content)
            all_sentences = _split_into_sentences(cleaned_text)

            if not all_sentences:
                logging.warning(f"WARNUNG: Keine Sätze in {file_path.name} nach Bereinigung gefunden. Überspringe.")
                if progress_callback:
                    progress_callback(i + 1, total_files, f"Keine Sätze in {file_path.name} nach Bereinigung gefunden. Überspringe.", "warning", file_path.name, job_id)
                continue

            chunks = [all_sentences[j:j + sentences_per_chunk] for j in range(0, len(all_sentences), sentences_per_chunk)]
            
            base_name = file_path.stem # Dateiname ohne Extension
            for k, sentence_group in enumerate(chunks):
                chunk_text = " ".join(sentence_group)
                filename = f"{base_name}_part_{k+1:03d}.txt"
                filepath_out = os.path.join(output_dir_full, filename)
                
                with open(filepath_out, "w", encoding="utf-8") as f:
                    # Der Titel wird hier nicht automatisch hinzugefügt, da dies reine Chunks sein sollen.
                    # Wenn du den Titel vor JEDEM Chunk haben willst, muss das hier wieder rein.
                    # f.write(f"{base_name}\n\n") # Optional, wenn Titel vor jedem Chunk gewünscht
                    f.write(chunk_text)
                logging.info(f"SUCCESS: Chunk {filename} erstellt.")
                total_chunks_created += 1

            processed_files_count += 1
            if progress_callback:
                progress_callback(i + 1, total_files, f"Datei {file_path.name} verarbeitet. Chunks erstellt.", "info", file_path.name, job_id)

        except Exception as e:
            message = f"ERROR: Fehler bei der Verarbeitung von {file_path.name}: {str(e)}"
            logging.error(message, exc_info=True)
            if progress_callback:
                progress_callback(i + 1, total_files, message, "error", file_path.name, job_id)

    final_message = f"🏁 Satz-Chunking beendet. {processed_files_count} Dateien verarbeitet, {total_chunks_created} Chunks erstellt."
    logging.info(final_message)
    if progress_callback:
        progress_callback(total_files, total_files, final_message, "complete", None, job_id)
        
    return {"status": "success", "message": final_message, "output_path": output_dir_full, "files_processed": processed_files_count, "chunks_created": total_chunks_created}


# =========================
# HAUPTFUNKTION FÜR KOMMANDOZEILEN-AUFRUF
# =========================
def main():
    parser = argparse.ArgumentParser(description="Splits text files into smaller chunks based on sentences.")
    parser.add_argument("--input", type=str, default=DEFAULT_INPUT_DIR,
                        help=f"Path to the input file or folder (e.g., '{os.path.basename(DEFAULT_INPUT_DIR)}').")
    parser.add_argument("--output", type=str, default=DEFAULT_OUTPUT_DIR,
                        help=f"Path to the output directory for sentence chunks (e.g., '{os.path.basename(DEFAULT_OUTPUT_DIR)}').")
    parser.add_argument("--count", type=int, default=DEFAULT_SENTENCES_PER_CHUNK,
                        help=f"Number of sentences per chunk. Default is {DEFAULT_SENTENCES_PER_CHUNK}.")
    args = parser.parse_args()

    logging.info("Starte Satz-Chunking von Kommandozeile.")
    
    # Ruft die neue API-Funktion auf
    chunk_sentences_api(
        input_path=args.input,
        output_dir=args.output,
        sentences_per_chunk=args.count,
        progress_callback=None # Kein Callback für Kommandozeilen-Aufruf
    )

if __name__ == "__main__":
    main()