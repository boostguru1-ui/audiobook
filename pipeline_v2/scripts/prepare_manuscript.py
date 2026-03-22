print("ICH BIN DIE RICHTIGE DATEI, der richtige Generator")
import os
import argparse
from docx import Document
from pathlib import Path # Für Path.glob
import logging
import sys
print("=== PYTHON DEBUG ===")
print(sys.executable)
print(sys.path)
print("====================")
print("PYTHON PFAD:", sys.executable)
# =========================
# KONFIGURATION
# =========================
# BASE_DIR sollte das Stammverzeichnis des Projekts sein
# Wenn dieses Skript in 'scripts/' liegt, gehen wir eine Ebene hoch.
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))

# Standard-Pfade (können über Argumente überschrieben werden)
DEFAULT_INPUT_DIR_MANUSCRIPT = os.path.join(BASE_DIR, "manuskript_input")
DEFAULT_OUTPUT_DIR_CHAPTERS = os.path.join(BASE_DIR, "chapters_text") # Angepasst an deinen gewünschten Output

# Logging-Setup
log_file_path = os.path.join(BASE_DIR, "logs", "prepare_manuscript.log")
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
    cleaned_text = text.replace(' ', '_')
    cleaned_text = cleaned_text.replace('/', '_')
    cleaned_text = cleaned_text.replace(':', '_')
    cleaned_text = cleaned_text.replace('?', '')
    cleaned_text = cleaned_text.replace('!', '')
    cleaned_text = cleaned_text.replace('.', '')
    cleaned_text = cleaned_text.replace('\t', '_')
    cleaned_text = ''.join(c for c in cleaned_text if c.isalnum() or c in ['_', '-']) # Nur erlaubte Zeichen
    return cleaned_text.strip('_') # Führende/Endende Unterstriche entfernen

def _save_chapter(number, title_raw, content_lines, output_dir, progress_callback=None, job_id=None):
    if not content_lines:
        return

    os.makedirs(output_dir, exist_ok=True)
    
    # Sicherstellen, dass der erste Eintrag in content_lines der Titel ist, falls er nicht schon da ist.
    # Dies ist wichtig für die von dir gewünschte Struktur: "Jedes TXT beginnt bei einem neuen Kapitel oder unterkapitel oder einer überschrift."
    # Wenn der Titel bereits in content_lines ist, vermeiden wir Duplikate.
    if content_lines and content_lines[0] != title_raw:
        final_content = [title_raw] + content_lines
    else:
        final_content = content_lines
        
    cleaned_title = _clean_filename_string(title_raw)
    filename = f"{number:02d}_{cleaned_title}.txt"
    filepath = os.path.join(output_dir, filename)

    try:
        with open(filepath, "w", encoding="utf-8") as f:
            f.write("\n\n".join(final_content).strip()) # Zwei Zeilenumbrüche zwischen Absätzen
        logging.info(f"SUCCESS: Kapitel gespeichert: {filename}")
        if progress_callback:
            progress_callback(0, 1, f"Kapitel gespeichert: {filename}", "success", filename, job_id) # Status als Erfolg
    except Exception as e:
        logging.error(f"ERROR: Fehler beim Speichern von {filename}: {str(e)}")
        if progress_callback:
            progress_callback(0, 1, f"Fehler beim Speichern von {filename}: {str(e)}", "error", filename, job_id) # Status als Fehler

# =========================
# HAUPT-VERARBEITUNGS-FUNKTION (für API-Aufrufe)
# =========================
def process_manuscript_api(
    input_docx_path: str,
    output_folder: str = DEFAULT_OUTPUT_DIR_CHAPTERS,
    progress_callback=None, # Callback-Funktion für Status-Updates
    job_id=None
):
    """
    Verarbeitet eine DOCX-Manuskriptdatei und teilt sie in Kapitel-Textdateien auf.
    Diese Funktion ist für die Integration in eine API/GUI vorgesehen.
    """
    logging.info(f"🚀 Starte Manuskriptverarbeitung für: {input_docx_path}")
    if progress_callback:
        progress_callback(0, 1, f"Starte Manuskriptverarbeitung für: {os.path.basename(input_docx_path)}", "info", None, job_id)

    # Pfad-Auflösung
    # Ermitteln Sie das Skriptverzeichnis relativ zu diesem Skript
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.abspath(os.path.join(script_dir, '..'))

    def _resolve_path_api(arg_path, default_base=project_root):
        if os.path.isabs(arg_path):
            return arg_path
        else:
            return os.path.abspath(os.path.join(default_base, arg_path))

    input_path_full = _resolve_path_api(input_docx_path, default_base=project_root)
    output_path_full = _resolve_path_api(output_folder, default_base=project_root)

    if not os.path.exists(input_path_full):
        message = f"ERROR: Eingabedatei nicht gefunden: {input_path_full}"
        logging.error(message)
        if progress_callback:
            progress_callback(0, 1, message, "error", None, job_id)
        return {"status": "error", "message": message}
    
    if not input_path_full.endswith('.docx'):
        message = f"ERROR: Eingabedatei ist keine .docx-Datei: {input_path_full}"
        logging.error(message)
        if progress_callback:
            progress_callback(0, 1, message, "error", None, job_id)
        return {"status": "error", "message": message}

    os.makedirs(output_path_full, exist_ok=True)
    
    logging.info(f"Lese DOCX-Datei: {input_path_full}")
    if progress_callback:
        progress_callback(0, 1, f"Lese DOCX-Datei: {os.path.basename(input_path_full)}", "info", None, job_id)

    try:
        doc = Document(input_path_full)
        chapter_num = 0
        current_title = "Einleitung" # Standardtitel für den Anfang
        current_content_lines = []
        
        paragraphs = doc.paragraphs
        total_paragraphs = len(paragraphs)

        for i, p in enumerate(paragraphs):
            paragraph_text = p.text.strip()
            
            if not paragraph_text:
                continue # Leere Absätze überspringen

            is_heading_1 = (p.style.name.startswith("Heading 1"))
            
            if is_heading_1:
                # Das vorherige Kapitel speichern, bevor ein neues beginnt
                if current_content_lines: # Nur speichern, wenn Inhalt vorhanden ist
                    _save_chapter(chapter_num, current_title, current_content_lines, output_path_full, progress_callback, job_id)
                    chapter_num += 1
                
                # Neues Kapitel starten
                current_title = paragraph_text
                current_content_lines = [paragraph_text] # Titel als ersten Eintrag im Inhalt
                logging.info(f"Neues Kapitel erkannt: {current_title}")
                if progress_callback:
                    progress_callback(i + 1, total_paragraphs, f"Kapitel erkannt: {current_title}", "info", current_title, job_id)
            else:
                current_content_lines.append(paragraph_text)
            
            # Optional: Fortschritts-Callback auch für jeden Absatz senden
            if progress_callback:
                progress_callback(i + 1, total_paragraphs, f"Verarbeite Absatz {i+1}/{total_paragraphs}", "progress", paragraph_text[:50], job_id)

        # Speichern des letzten Kapitels
        if current_content_lines:
            _save_chapter(chapter_num, current_title, current_content_lines, output_path_full, progress_callback, job_id)
            chapter_num += 1

        final_message = f"SUCCESS: Manuskriptverarbeitung beendet. {chapter_num} Kapitel extrahiert."
        logging.info(final_message)
        if progress_callback:
            progress_callback(total_paragraphs, total_paragraphs, final_message, "complete", None, job_id)
        return {"status": "success", "message": final_message, "output_path": output_path_full, "chapters_count": chapter_num}

    except Exception as e:
        message = f"ERROR: Fehler bei der Extraktion: {str(e)}"
        logging.error(message, exc_info=True)
        if progress_callback:
            progress_callback(0, 1, message, "error", None, job_id)
        return {"status": "error", "message": message}

# =========================
# HAUPTFUNKTION FÜR KOMMANDOZEILEN-AUFRUF
# =========================
def main():
    parser = argparse.ArgumentParser(description="Processes a DOCX manuscript and splits it into chapter text files.")
    parser.add_argument("--input", type=str, default=None,
                        help=f"Path to the input DOCX file (e.g., '{os.path.join(DEFAULT_INPUT_DIR_MANUSCRIPT, 'erfolg.docx')}').")
    parser.add_argument("--output", type=str, default=DEFAULT_OUTPUT_DIR_CHAPTERS,
                        help=f"Path to the output directory for chapter text files (e.g., '{os.path.basename(DEFAULT_OUTPUT_DIR_CHAPTERS)}').")
    
    args = parser.parse_args()

    # Wenn kein Input angegeben, verwende den Standardpfad mit einem Beispielnamen
    input_file = args.input
    if not input_file:
        example_docx = os.path.join(DEFAULT_INPUT_DIR_MANUSCRIPT, "erfolg.docx")
        logging.info(f"Keine Input-DOCX angegeben. Versuche Standarddatei: {example_docx}")
        input_file = example_docx
    
    logging.info("Starte Manuskriptverarbeitung von Kommandozeile.")
    
    # Ruft die neue API-Funktion auf
    process_manuscript_api(
        input_docx_path=input_file,
        output_folder=args.output,
        progress_callback=None # Kein Callback für Kommandozeilen-Aufruf
    )


if __name__ == "__main__":
    main()
