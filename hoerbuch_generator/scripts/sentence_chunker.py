import os
import re
import argparse
import logging
from logging import StreamHandler
import sys
from pathlib import Path

# =========================
# KONFIGURATION
# =========================
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
DEFAULT_INPUT_DIR = os.path.join(BASE_DIR, "subchapters_text") 
DEFAULT_OUTPUT_DIR = os.path.join(BASE_DIR, "chunks_text")
DEFAULT_SENTENCES_PER_CHUNK = 3

# Logging-Setup
log_file_path = os.path.join(BASE_DIR, "logs", "sentence_chunker.log")
os.makedirs(os.path.dirname(log_file_path), exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file_path),
        StreamHandler(sys.stdout) # Auch auf Konsole ausgeben
    ]
)

# =========================
# HELPER-FUNKTIONEN
# =========================
def _clean_text_body(text):
    """Entfernt technische Fragmente wie 'chunk 001' oder Nummernsalat."""
    text = re.sub(r'\d+\s+\d+\s+\d+', '', text)
    text = re.sub(r'(?i)chunk\s+\d+', '', text)
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

def _split_into_sentences(text):
    """Teilt Text in Sätze auf (. ! ?)."""
    # Fügt einen Punkt hinzu, falls der Text nicht mit einem Satzendezeichen endet,
    # um sicherzustellen, dass der letzte Satz auch getrennt wird.
    if text and not re.search(r'[.!?]$', text.strip()):
        text += '.'
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())
    return [s for s in sentences if s.strip()]

def _resolve_path_api(arg_path, default_base, param_name="unknown_param"):
    """Löst einen Pfad auf, macht ihn absolut und prüft auf None/leere Strings."""
    if arg_path is None or not isinstance(arg_path, str) or not arg_path.strip():
        logging.error(f"ERROR: Pfadparameter '{param_name}' ist ungültig (None, kein String oder leer) in _resolve_path_api. Default_base: {default_base}, Arg_path: {arg_path}")
        return None
    
    if os.path.isabs(arg_path):
        return arg_path
    else:
        return os.path.abspath(os.path.join(default_base, arg_path))

# =========================
# HAUPT-VERARBEITUNGS-FUNKTION (für API-Aufrufe)
# =========================
def chunk_sentences_api(
    input_path: str = None, # Geändert: Standardwert ist jetzt None
    output_dir: str = None, # Geändert: Standardwert ist jetzt None
    sentences_per_chunk: int = DEFAULT_SENTENCES_PER_CHUNK,
    progress_callback=None,
    job_id=None
):
    # Sicherstellen, dass input_path und output_dir Standardwerte haben, wenn sie None sind
    if input_path is None:
        input_path = DEFAULT_INPUT_DIR
    if output_dir is None:
        output_dir = DEFAULT_OUTPUT_DIR

    logging.info(f"🚀 Starte Satz-Chunking für Input: {input_path}, Output: {output_dir}, Sätze/Chunk: {sentences_per_chunk}")
    if progress_callback:
        progress_callback(0, 1, f"Starte Satz-Chunking für: {os.path.basename(input_path) if input_path else 'Kein Input-Pfad angegeben'}", "info", None, job_id)
    
    project_root = BASE_DIR # BASE_DIR ist bereits der Projektstamm
    
    # --- Wichtige Null-Checks und Fehlerbehandlung für Input-Pfade ---
    input_path_full = _resolve_path_api(input_path, default_base=project_root, param_name="input_path")
    output_dir_full = _resolve_path_api(output_dir, default_base=project_root, param_name="output_dir")

    # Erneute Prüfung nach Auflösung
    if input_path_full is None or not os.path.exists(input_path_full):
        message = f"ERROR: Input-Pfad nicht gefunden oder ungültig nach Auflösung: {input_path_full if input_path_full else input_path}"
        logging.error(message)
        if progress_callback:
            progress_callback(0, 1, message, "error", None, job_id)
        return {"status": "error", "message": message}

    if output_dir_full is None:
        message = f"ERROR: Output-Pfad für Satz-Chunking ist ungültig (None nach Auflösung): {output_dir}"
        logging.error(message)
        if progress_callback:
            progress_callback(0, 1, message, "error", None, job_id)
        return {"status": "error", "message": message}

    # Stelle sicher, dass der output_dir_full Ordner existiert
    try:
        os.makedirs(output_dir_full, exist_ok=True)
    except Exception as e:
        message = f"ERROR: Kann Output-Ordner nicht erstellen {output_dir_full}: {str(e)}"
        logging.error(message, exc_info=True)
        if progress_callback:
            progress_callback(0, 1, message, "error", None, job_id)
        return {"status": "error", "message": message}

    logging.info(f"Output-Ordner für Chunks: {output_dir_full}")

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

            raw_content = " ".join(lines)
            cleaned_text = _clean_text_body(raw_content)
            all_sentences = _split_into_sentences(cleaned_text)

            if not all_sentences:
                logging.warning(f"WARNUNG: Keine Sätze in {file_path.name} nach Bereinigung gefunden. Überspringe.")
                if progress_callback:
                    progress_callback(i + 1, total_files, f"Keine Sätze in {file_path.name} nach Bereinigung gefunden. Überspringe.", "warning", file_path.name, job_id)
                continue

            chunks = [all_sentences[j:j + sentences_per_chunk] for j in range(0, len(all_sentences), sentences_per_chunk)]
            base_name = file_path.stem 

            for k, sentence_group in enumerate(chunks):
                chunk_text = " ".join(sentence_group)
                filename = f"{base_name}_part_{k+1:03d}.txt"
                filepath_out = os.path.join(output_dir_full, filename)
                with open(filepath_out, "w", encoding="utf-8") as f:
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
    chunk_sentences_api(
        input_path=args.input,
        output_dir=args.output,
        sentences_per_chunk=args.count,
        progress_callback=None 
    )

if __name__ == "__main__":
    main()