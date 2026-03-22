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

# Standard Input-Ordner (für initiale Chunks)
# Dein Original-Skript verwendete 'rerender_chunks' als impliziten Input.
# Hier setzen wir 'chunks_text' als neuen Standard, da es die Ausgabe von sentence_chunker ist.
# Aber über die API/CLI ist es flexibel.
DEFAULT_INPUT_FOLDER = os.path.join(BASE_DIR, "chunks_text") 
DEFAULT_OUTPUT_FOLDER = os.path.join(BASE_DIR, "tts_ready_chunks")

# Logging-Setup
log_file_path = os.path.join(BASE_DIR, "logs", "format_tts_chunks.log")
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
def _format_text_for_tts(text):
    """
    Formatiert Text-Chunks für eine bessere TTS-Verarbeitung.
    Ersetzt spezifische Begriffe und Satzzeichen für bessere Lesepausen.
    """
    # State Varianten ersetzen
    text = re.sub(r"\bState\b", "Zustand", text)
    text = re.sub(r"\bStates\b", "Zustände", text)
    text = re.sub(r"\bstate\b", "Zustand", text)
    text = re.sub(r"\bstates\b", "Zustände", text)
    
    # state- oder statebased etc.
    text = re.sub(r"\bstate-", "Zustands-", text)

    # Gedankenstriche für bessere Lesepausen
    # Original war .replace("–", ". "), ich füge einen Punkt für eine Pause ein
    text = text.replace("–", ". ") 

    # Doppelpunkte als Pause
    # Original war text = text.sub(":", ". ", text), korrigiert zu re.sub
    text = re.sub(r":", ". ", text)
    
    # Mehrere Leerzeichen entfernen
    text = re.sub(r"\s+", " ", text)
    return text.strip()

# =========================
# HAUPT-VERARBEITUNGS-FUNKTION (für API-Aufrufe)
# =========================
def format_tts_chunks_api(
    input_folder: str = DEFAULT_INPUT_FOLDER,
    output_folder: str = DEFAULT_OUTPUT_FOLDER,
    progress_callback=None, # Callback-Funktion für Status-Updates
    job_id=None
):
    """
    Formatiert Text-Chunks für die TTS-Verarbeitung.
    Für API/GUI-Integration.
    """
    logging.info(f"🚀 Starte TTS-Chunk-Formatierung für: {input_folder}")
    if progress_callback:
        progress_callback(0, 1, f"Starte TTS-Chunk-Formatierung für: {os.path.basename(input_folder)}", "info", None, job_id)

    # Pfad-Auflösung
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.abspath(os.path.join(script_dir, '..'))

    def _resolve_path_api(arg_path, default_base=project_root):
        if os.path.isabs(arg_path):
            return arg_path
        else:
            return os.path.abspath(os.path.join(default_base, arg_path))

    input_folder_full = _resolve_path_api(input_folder, default_base=project_root)
    output_folder_full = _resolve_path_api(output_folder, default_base=project_root)

    if not os.path.exists(input_folder_full):
        message = f"ERROR: Input-Ordner nicht gefunden: {input_folder_full}"
        logging.error(message)
        if progress_callback:
            progress_callback(0, 1, message, "error", None, job_id)
        return {"status": "error", "message": message}
    
    os.makedirs(output_folder_full, exist_ok=True)
    logging.info(f"Formatiere Chunks von: {input_folder_full}")
    logging.info(f"Speichere formatierte Chunks in: {output_folder_full}")

    # Dateien finden
    txt_files = sorted(Path(input_folder_full).glob("*.txt"))
    
    if not txt_files:
        message = f"WARNUNG: Keine .txt Dateien im Input-Ordner gefunden: {input_folder_full}"
        logging.warning(message)
        if progress_callback:
            progress_callback(0, 1, message, "warning", None, job_id)
        return {"status": "warning", "message": message}

    total_files = len(txt_files)
    processed_count = 0

    if progress_callback:
        progress_callback(0, total_files, f"Starte Formatierung von {total_files} Chunks...", "info", None, job_id)

    for i, file_path in enumerate(txt_files):
        try:
            with open(file_path, encoding="utf-8") as f:
                text = f.read()
            
            formatted_text = _format_text_for_tts(text)
            outpath = os.path.join(output_folder_full, file_path.name) # Behält Original-Dateiname bei
            
            with open(outpath, "w", encoding="utf-8") as f:
                f.write(formatted_text)
            
            logging.info(f"SUCCESS: Formatiert: {file_path.name}")
            if progress_callback:
                progress_callback(i + 1, total_files, f"Formatiert: {file_path.name}", "info", file_path.name, job_id)
            processed_count += 1

        except Exception as e:
            message = f"ERROR: Fehler beim Formatieren von {file_path.name}: {str(e)}"
            logging.error(message, exc_info=True)
            if progress_callback:
                progress_callback(i + 1, total_files, message, "error", file_path.name, job_id)

    final_message = f"🏁 TTS-Chunk-Formatierung beendet. {processed_count} Dateien erfolgreich formatiert."
    if processed_count == 0 and total_files > 0:
        final_message = f"WARNUNG: Keine .txt Dateien erfolgreich formatiert im Ordner {input_folder_full}."
        logging.warning(final_message)
        status_type = "warning"
    else:
        logging.info(final_message)
        status_type = "complete"

    if progress_callback:
        progress_callback(total_files, total_files, final_message, status_type, None, job_id)
        
    return {"status": status_type, "message": final_message, "output_path": output_folder_full, "files_processed": processed_count}


# =========================
# HAUPTFUNKTION FÜR KOMMANDOZEILEN-AUFRUF
# =========================
def main():
    parser = argparse.ArgumentParser(description="Formats text chunks for TTS processing.")
    parser.add_argument("--input_folder", type=str, default=DEFAULT_INPUT_FOLDER,
                        help=f"Specify the input folder for chunks. Default is '{os.path.basename(DEFAULT_INPUT_FOLDER)}'.")
    parser.add_argument("--output_folder", type=str, default=DEFAULT_OUTPUT_FOLDER,
                        help=f"Specify the output folder for formatted chunks. Default is '{os.path.basename(DEFAULT_OUTPUT_FOLDER)}'.")
    
    args = parser.parse_args()

    logging.info("Starte TTS-Chunk-Formatierung von Kommandozeile.")
    
    # Ruft die neue API-Funktion auf
    format_tts_chunks_api(
        input_folder=args.input_folder,
        output_folder=args.output_folder,
        progress_callback=None # Kein Callback für Kommandozeilen-Aufruf
    )

if __name__ == "__main__":
    main()
