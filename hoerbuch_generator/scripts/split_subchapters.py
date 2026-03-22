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
DEFAULT_INPUT_DIR = os.path.join(BASE_DIR, "chapters_text") # Standard-Input: Die Kapiteltexte
DEFAULT_OUTPUT_DIR = os.path.join(BASE_DIR, "subchapters_text") # Standard-Output: Unterkapiteltexte

# Logging-Setup
log_file_path = os.path.join(BASE_DIR, "logs", "split_subchapters.log")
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
def _clean_filename_string(text):
    """Bereinigt einen String für die Verwendung in Dateinamen.
    Entfernt ungültige Zeichen und ersetzt Leerzeichen durch Unterstriche.
    """
    cleaned_text = re.sub(r"[^\w\s-]", "_", text) # Erlaubt Alphanumerische, Leerzeichen und Bindestriche
    cleaned_text = cleaned_text.strip().replace(" ", "_") # Leerzeichen zu Unterstrichen
    return cleaned_text[:50] # Dateinamen nicht zu lang machen

def _save_subchapter(content_lines, chapter_name_raw, sub_count, sub_title_raw, output_dir, progress_callback=None, job_id=None):
    if not content_lines:
        return
    os.makedirs(output_dir, exist_ok=True)
    
    if content_lines and content_lines[0] != sub_title_raw:
        final_content = [sub_title_raw] + content_lines
    else:
        final_content = content_lines
        
    cleaned_chapter_name = _clean_filename_string(chapter_name_raw)
    cleaned_sub_title = _clean_filename_string(sub_title_raw)

    filename = f"{cleaned_chapter_name}_sub_{sub_count:02d}_{cleaned_sub_title}.txt"
    filepath = os.path.join(output_dir, filename)
    try:
        with open(filepath, "w", encoding="utf-8") as f:
            f.write("\n\n".join(final_content).strip()) # Zwei Zeilenumbrüche zwischen Absätzen
        logging.info(f"SUCCESS: Unterkapitel gespeichert: {filename}")
        if progress_callback:
            progress_callback(0, 1, f"Unterkapitel gespeichert: {filename}", "success", filename, job_id)
    except Exception as e:
        logging.error(f"ERROR: Fehler beim Speichern von {filename}: {str(e)}")
        if progress_callback:
            progress_callback(0, 1, f"Fehler beim Speichern von {filename}: {str(e)}", "error", filename, job_id)

# =========================
# HAUPT-VERARBEITUNGS-FUNKTION (für API-Aufrufe)
# =========================
def split_subchapters_api(
    input_path: str, # Kann Datei oder Ordner sein
    output_dir: str = None, # Geändert: Standardwert ist jetzt None, wird unten behandelt
    progress_callback=None, # Callback-Funktion für Status-Updates
    job_id=None
):
    # Sicherstellen, dass output_dir einen Standardwert hat, wenn er nicht explizit übergeben wird oder None ist
    if output_dir is None:
        output_dir = DEFAULT_OUTPUT_DIR

    logging.info(f"🚀 Starte Unterkapitel-Aufteilung für Input: {input_path}, Output: {output_dir}")
    if progress_callback:
        progress_callback(0, 1, f"Starte Unterkapitel-Aufteilung für: {os.path.basename(input_path) if input_path else 'Kein Input-Pfad angegeben'}", "info", None, job_id)
    
    project_root = BASE_DIR 

    def _resolve_path_api(arg_path, default_base=project_root, param_name="unknown_param"):
        if arg_path is None or not isinstance(arg_path, str) or not arg_path.strip(): # Explizite Prüfung, ob String nicht leer ist
            logging.error(f"ERROR: Pfadparameter '{param_name}' ist ungültig (None, kein String oder leer) in _resolve_path_api. Default_base: {default_base}, Arg_path: {arg_path}")
            return None
        
        if os.path.isabs(arg_path):
            return arg_path
        else:
            return os.path.abspath(os.path.join(default_base, arg_path))

    # --- Wichtige Null-Checks und Fehlerbehandlung für Input-Pfade ---
    input_path_full = _resolve_path_api(input_path, default_base=project_root, param_name="input_path")
    output_dir_full = _resolve_path_api(output_dir, default_base=project_root, param_name="output_dir") # Hier auch param_name übergeben

    # Erneute Prüfung nach Auflösung
    if input_path_full is None or not os.path.exists(input_path_full):
        message = f"ERROR: Input-Pfad nicht gefunden oder ungültig nach Auflösung: {input_path_full if input_path_full else input_path}"
        logging.error(message)
        if progress_callback:
            progress_callback(0, 1, message, "error", None, job_id)
        return {"status": "error", "message": message}

    if output_dir_full is None: # Output-Ordner muss ein gültiger String sein
        message = f"ERROR: Output-Pfad für Unterkapitel-Aufteilung ist ungültig (None nach Auflösung): {output_dir}"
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

    logging.info(f"Output-Ordner für Unterkapitel: {output_dir_full}")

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
    total_subchapters_created = 0

    if progress_callback:
        progress_callback(0, total_files, f"Starte Aufteilung von {total_files} Dateien...", "info", None, job_id)

    for i, file_path in enumerate(files_to_process):
        try:
            chapter_name = file_path.stem # Dateiname ohne Extension wird zum Kapitelnamen
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read().split("\n")
            
            if not content: 
                logging.warning(f"WARNUNG: Datei {file_path.name} ist leer. Überspringe.")
                if progress_callback:
                    progress_callback(i + 1, total_files, f"Datei {file_path.name} ist leer. Überspringe.", "warning", file_path.name, job_id)
                continue

            sub_count = 0
            current_text_lines = []
            current_sub_title = "Einleitung" # Standardtitel für den Beginn des Kapitels

            for j, line in enumerate(content):
                stripped_line = line.strip()
                # Findet "1.1 Titel", aber ignoriert einfache Listen
                if re.match(r'^\d+\.\d+(\s+|$)', stripped_line):
                    if current_text_lines and any(l.strip() for l in current_text_lines): 
                        _save_subchapter(current_text_lines, chapter_name, sub_count, current_sub_title, output_dir_full, progress_callback, job_id)
                        total_subchapters_created += 1
                    
                    sub_count += 1
                    current_sub_title = stripped_line
                    current_text_lines = [stripped_line]
                    logging.info(f"Unterkapitel erkannt in {file_path.name}: {current_sub_title}")
                else:
                    current_text_lines.append(line)

            # Speichern des letzten Unterkapitels für die aktuelle Datei
            if current_text_lines:
                _save_subchapter(current_text_lines, chapter_name, sub_count, current_sub_title, output_dir_full, progress_callback, job_id)
                total_subchapters_created += 1
            
            processed_files_count += 1
            if progress_callback:
                progress_callback(i + 1, total_files, f"Datei {file_path.name} verarbeitet. Unterkapitel erstellt.", "info", file_path.name, job_id)

        except Exception as e:
            message = f"ERROR: Fehler bei der Verarbeitung von {file_path.name}: {str(e)}"
            logging.error(message, exc_info=True)
            if progress_callback:
                progress_callback(i + 1, total_files, message, "error", file_path.name, job_id)

    final_message = f"🏁 Unterkapitel-Aufteilung beendet. {processed_files_count} Dateien verarbeitet, {total_subchapters_created} Unterkapitel erstellt."
    logging.info(final_message)
    if progress_callback:
        progress_callback(total_files, total_files, final_message, "complete", None, job_id)
    
    return {"status": "success", "message": final_message, "output_path": output_dir_full, "files_processed": processed_files_count, "subchapters_created": total_subchapters_created}

# =========================
# HAUPTFUNKTION FÜR KOMMANDOZEILEN-AUFRUF
# =========================
def main():
    parser = argparse.ArgumentParser(description="Splits text files into subchapters.")
    parser.add_argument("--input", type=str, default=DEFAULT_INPUT_DIR,
                        help=f"Path to the input file or folder (e.g., '{os.path.basename(DEFAULT_INPUT_DIR)}').")
    parser.add_argument("--output", type=str, default=DEFAULT_OUTPUT_DIR,
                        help=f"Path to the output directory for subchapters (e.g., '{os.path.basename(DEFAULT_OUTPUT_DIR)}').")
    args = parser.parse_args()
    logging.info("Starte Unterkapitel-Aufteilung von Kommandozeile.")

    split_subchapters_api(
        input_path=args.input,
        output_dir=args.output,
        progress_callback=None # Kein Callback für Kommandozeilen-Aufruf
    )

if __name__ == "__main__":
    main()