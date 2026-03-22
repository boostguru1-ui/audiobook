import os
import json
import subprocess
import sys
from datetime import datetime
from flask import Flask, render_template, jsonify, request, send_from_directory
import threading
import time
import uuid
import logging

# ==================== Logging-Setup für Flask-App ====================
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
app_logger = logging.getLogger(__name__)

# ==================== Pfad-Konfiguration für Skripte ====================
_current_dir = os.path.dirname(os.path.abspath(__file__))
_scripts_path = os.path.join(_current_dir, 'scripts')
if _scripts_path not in sys.path:
    sys.path.append(_scripts_path)
    
# Hier definieren wir Flask explizit mit dem aktuellen Ordner
app = Flask(__name__, 
            template_folder=os.path.join(_current_dir, 'templates'),
            static_folder=os.path.join(_current_dir, 'static'))

# ==================== Import von Generator-Funktionen und Defaults ====================
# --- hoerbuch_generator.py ---
try:
    from hoerbuch_generator import generate_audiobook_api, DEFAULT_INPUT_FOLDER, DEFAULT_REF_AUDIO, DEFAULT_REF_TEXT, DEFAULT_LANGUAGE, DEFAULT_BATCH_SIZE, DEFAULT_MAX_WORKERS
except ImportError as e:
    app_logger.error(f"Fehler beim Importieren von hoerbuch_generator: {e}")
    app_logger.error("Bitte stellen Sie sicher, dass hoerbuch_generator.py im 'scripts'-Unterordner vorhanden ist.")
    DEFAULT_INPUT_FOLDER = os.path.join(_current_dir, "tts_ready_chunks")
    DEFAULT_REF_AUDIO = os.path.join(_current_dir, "misc", "ref_audio.wav")
    DEFAULT_REF_TEXT = "Einleitung. Besondere Zeiten erfordern besondere Maßnahmen. Der Grundstein für dieses Buch wurde während der Pandemie gelegt, einer besonderen Zeit für mich."
    DEFAULT_LANGUAGE = "German"
    DEFAULT_BATCH_SIZE = 16
    DEFAULT_MAX_WORKERS = 6
    def generate_audiobook_api(*args, **kwargs):
        app_logger.error("generate_audiobook_api ist nicht verfügbar.")
        return {"status": "error", "message": "generate_audiobook_api ist nicht verfügbar."}

# --- prepare_manuscript.py ---
try:
    from prepare_manuscript import process_manuscript_api, DEFAULT_INPUT_DIR_MANUSCRIPT, DEFAULT_OUTPUT_DIR_CHAPTERS
except ImportError as e:
    app_logger.error(f"Fehler beim Importieren von prepare_manuscript: {e}")
    app_logger.error("Bitte stellen Sie sicher, dass prepare_manuscript.py im 'scripts'-Unterordner vorhanden ist.")
    DEFAULT_INPUT_DIR_MANUSCRIPT = os.path.join(_current_dir, "manuskript_input")
    DEFAULT_OUTPUT_DIR_CHAPTERS = os.path.join(_current_dir, "chapters_text")
    def process_manuscript_api(*args, **kwargs):
        app_logger.error("process_manuscript_api ist nicht verfügbar.")
        return {"status": "error", "message": "process_manuskript_api ist nicht verfügbar."}

# --- split_subchapters.py ---
try:
    from split_subchapters import split_subchapters_api, DEFAULT_INPUT_DIR as DEFAULT_INPUT_DIR_SUBCHAPTERS, DEFAULT_OUTPUT_DIR as DEFAULT_OUTPUT_DIR_SUBCHAPTERS
except ImportError as e:
    app_logger.error(f"Fehler beim Importieren von split_subchapters: {e}")
    app_logger.error("Bitte stellen Sie sicher, dass split_subchapters.py im 'scripts'-Unterordner vorhanden ist.")
    DEFAULT_INPUT_DIR_SUBCHAPTERS = os.path.join(_current_dir, "chapters_text")
    DEFAULT_OUTPUT_DIR_SUBCHAPTERS = os.path.join(_current_dir, "subchapters_text")
    def split_subchapters_api(*args, **kwargs):
        app_logger.error("split_subchapters_api ist nicht verfügbar.")
        return {"status": "error", "message": "split_subchapters_api ist nicht verfügbar."}

# --- sentence_chunker.py ---
try:
    from sentence_chunker import chunk_sentences_api, DEFAULT_INPUT_DIR as DEFAULT_INPUT_DIR_SENTENCE_CHUNKS, DEFAULT_OUTPUT_DIR as DEFAULT_OUTPUT_DIR_SENTENCE_CHUNKS, DEFAULT_SENTENCES_PER_CHUNK
except ImportError as e:
    app_logger.error(f"Fehler beim Importieren von sentence_chunker: {e}")
    app_logger.error("Bitte stellen Sie sicher, dass sentence_chunker.py im 'scripts'-Unterordner vorhanden ist.")
    DEFAULT_INPUT_DIR_SENTENCE_CHUNKS = os.path.join(_current_dir, "subchapters_text") # Oder chapters_text
    DEFAULT_OUTPUT_DIR_SENTENCE_CHUNKS = os.path.join(_current_dir, "chunks_text")
    DEFAULT_SENTENCES_PER_CHUNK = 3
    def chunk_sentences_api(*args, **kwargs):
        app_logger.error("chunk_sentences_api ist nicht verfügbar.")
        return {"status": "error", "message": "chunk_sentences_api ist nicht verfügbar."}

# --- format_tts_chunks.py ---
try:
    from format_tts_chunks import format_tts_chunks_api, DEFAULT_INPUT_FOLDER as DEFAULT_INPUT_FOLDER_FORMAT_TTS, DEFAULT_OUTPUT_FOLDER as DEFAULT_OUTPUT_FOLDER_FORMAT_TTS
except ImportError as e:
    app_logger.error(f"Fehler beim Importieren von format_tts_chunks: {e}")
    app_logger.error("Bitte stellen Sie sicher, dass format_tts_chunks.py im 'scripts'-Unterordner vorhanden ist.")
    DEFAULT_INPUT_FOLDER_FORMAT_TTS = os.path.join(_current_dir, "chunks_text")
    DEFAULT_OUTPUT_FOLDER_FORMAT_TTS = os.path.join(_current_dir, "tts_ready_chunks")
    def format_tts_chunks_api(*args, **kwargs):
        app_logger.error("format_tts_chunks_api ist nicht verfügbar.")
        return {"status": "error", "message": "format_tts_chunks_api ist nicht verfügbar."}


# ==================== KONFIGURATION ====================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads') # Für zukünftigen Datei-Upload
OUTPUT_FOLDER = os.path.join(BASE_DIR, 'output_audio') # Für finale Audio-Dateien

# ==================== GLOBALE STATUSVERWALTUNG ====================
# Für Hörbuch-Generierung
generation_tasks = {}
generation_lock = threading.Lock() 

# Für Manuskript-Verarbeitung
manuscript_processing_tasks = {}
manuscript_processing_lock = threading.Lock()

# Für Unterkapitel-Aufteilung
subchapter_splitting_tasks = {}
subchapter_splitting_lock = threading.Lock()

# Für Satz-Chunking
sentence_chunking_tasks = {}
sentence_chunking_lock = threading.Lock()

# Für TTS-Chunk-Formatierung
tts_formatting_tasks = {}
tts_formatting_lock = threading.Lock()


# ==================== CALLBACK-FUNKTIONEN ====================
def update_generation_status(job_id, current, total, message, status_type, chunk_id=""):
    with generation_lock:
        if job_id not in generation_tasks:
            generation_tasks[job_id] = {'status': 'starting', 'progress': 0, 'message': 'Initialisiere...', 'current_chunk': '', 'total_chunks': total, 'status_type': 'info', 'timestamp': datetime.now().isoformat()}
        
        progress_percentage = (current / total * 100) if total > 0 else 0
        generation_tasks[job_id].update({
            'status': status_type, 'progress': round(progress_percentage), 'message': message,
            'current_chunk': chunk_id, 'total_chunks': total, 'status_type': status_type,
            'timestamp': datetime.now().isoformat()
        })
    app_logger.info(f"[Audio-Job {job_id}] Progress: {progress_percentage:.1f}% - {message}")

def update_manuscript_status(job_id, current, total, message, status_type, item_id="", context=None):
    with manuscript_processing_lock:
        if job_id not in manuscript_processing_tasks:
            manuscript_processing_tasks[job_id] = {'status': 'starting', 'progress': 0, 'message': 'Initialisiere Manuskriptverarbeitung...', 'current_item': '', 'total_items': total, 'status_type': 'info', 'timestamp': datetime.now().isoformat()}
        
        progress_percentage = (current / total * 100) if total > 0 else 0
        manuscript_processing_tasks[job_id].update({
            'status': status_type, 'progress': round(progress_percentage), 'message': message,
            'current_item': item_id, 'total_items': total, 'status_type': status_type,
            'timestamp': datetime.now().isoformat()
        })
    app_logger.info(f"[Manuskript-Job {job_id}] Progress: {progress_percentage:.1f}% - {message}")

def update_subchapter_status(job_id, current, total, message, status_type, item_id="", context=None):
    with subchapter_splitting_lock:
        if job_id not in subchapter_splitting_tasks:
            subchapter_splitting_tasks[job_id] = {'status': 'starting', 'progress': 0, 'message': 'Initialisiere Unterkapitel-Aufteilung...', 'current_item': '', 'total_items': total, 'status_type': 'info', 'timestamp': datetime.now().isoformat()}
        
        progress_percentage = (current / total * 100) if total > 0 else 0
        subchapter_splitting_tasks[job_id].update({
            'status': status_type, 'progress': round(progress_percentage), 'message': message,
            'current_item': item_id, 'total_items': total, 'status_type': status_type,
            'timestamp': datetime.now().isoformat()
        })
    app_logger.info(f"[Subchapter-Job {job_id}] Progress: {progress_percentage:.1f}% - {message}")

def update_sentence_chunking_status(job_id, current, total, message, status_type, item_id="", context=None):
    with sentence_chunking_lock:
        if job_id not in sentence_chunking_tasks:
            sentence_chunking_tasks[job_id] = {'status': 'starting', 'progress': 0, 'message': 'Initialisiere Satz-Chunking...', 'current_item': '', 'total_items': total, 'status_type': 'info', 'timestamp': datetime.now().isoformat()}
        
        progress_percentage = (current / total * 100) if total > 0 else 0
        sentence_chunking_tasks[job_id].update({
            'status': status_type, 'progress': round(progress_percentage), 'message': message,
            'current_item': item_id, 'total_items': total, 'status_type': status_type,
            'timestamp': datetime.now().isoformat()
        })
    app_logger.info(f"[SentenceChunker-Job {job_id}] Progress: {progress_percentage:.1f}% - {message}")

def update_tts_formatting_status(job_id, current, total, message, status_type, item_id="", context=None):
    with tts_formatting_lock:
        if job_id not in tts_formatting_tasks:
            tts_formatting_tasks[job_id] = {'status': 'starting', 'progress': 0, 'message': 'Initialisiere TTS-Formatierung...', 'current_item': '', 'total_items': total, 'status_type': 'info', 'timestamp': datetime.now().isoformat()}
        
        progress_percentage = (current / total * 100) if total > 0 else 0
        tts_formatting_tasks[job_id].update({
            'status': status_type, 'progress': round(progress_percentage), 'message': message,
            'current_item': item_id, 'total_items': total, 'status_type': status_type,
            'timestamp': datetime.now().isoformat()
        })
    app_logger.info(f"[TTSFormatter-Job {job_id}] Progress: {progress_percentage:.1f}% - {message}")


# ==================== THREAD-FUNKTIONEN ====================
def run_generation_in_thread(job_id, params):
    try:
        app_logger.info(f"Starte Hörbuch-Generierung in Thread für Job {job_id} mit Parametern: {params}")
        result = generate_audiobook_api(
            input_folder=params.get('input_folder'),
            output_dir=params.get('output_dir'),
            ref_audio=params.get('ref_audio'),
            ref_text=params.get('ref_text'),
            language=params.get('language'),
            batch_size=params.get('batch_size'),
            max_workers=params.get('max_workers'),
            specific_chunk_paths=params.get('specific_chunk_paths'),
            progress_callback=lambda current, total, message, status_type, chunk_id: update_generation_status(job_id, current, total, message, status_type, chunk_id)
        )
        with generation_lock:
            if result and result.get("status") == "success":
                generation_tasks[job_id]['status'] = 'complete'
                generation_tasks[job_id]['message'] = result.get("message", "Generierung erfolgreich abgeschlossen.")
                generation_tasks[job_id]['output_path'] = result.get("output_path")
            else:
                generation_tasks[job_id]['status'] = 'error'
                generation_tasks[job_id]['message'] = result.get("message", "Ein unbekannter Fehler ist aufgetreten.")
            generation_tasks[job_id]['progress'] = 100
            generation_tasks[job_id]['status_type'] = result.get("status", "error")
            generation_tasks[job_id]['timestamp'] = datetime.now().isoformat()
    except Exception as e:
        app_logger.error(f"Fehler im Generierungs-Thread für Job {job_id}: {e}", exc_info=True)
        with generation_lock:
            generation_tasks[job_id].update({
                'status': 'error', 'message': f"Generierungs-Thread abgestürzt: {str(e)}",
                'progress': 0, 'status_type': 'error', 'timestamp': datetime.now().isoformat()
            })

def run_manuscript_processing_in_thread(job_id, params):
    try:
        app_logger.info(f"Starte Manuskriptverarbeitung in Thread für Job {job_id} mit Parametern: {params}")
        result = process_manuscript_api(
            input_docx_path=params.get('input_docx_path'),
            output_folder=params.get('output_folder'),
            progress_callback=lambda current, total, message, status_type, item_id, cb_job_id: update_manuscript_status(cb_job_id, current, total, message, status_type, item_id),
            job_id=job_id
        )
        with manuscript_processing_lock:
            if result and result.get("status") == "success":
                manuscript_processing_tasks[job_id]['status'] = 'complete'
                manuscript_processing_tasks[job_id]['message'] = result.get("message", "Manuskriptverarbeitung erfolgreich abgeschlossen.")
                manuscript_processing_tasks[job_id]['output_path'] = result.get("output_path")
            else:
                manuscript_processing_tasks[job_id]['status'] = 'error'
                manuscript_processing_tasks[job_id]['message'] = result.get("message", "Ein unbekannter Fehler ist aufgetreten.")
            manuscript_processing_tasks[job_id]['progress'] = 100
            manuscript_processing_tasks[job_id]['status_type'] = result.get("status", "error")
            manuscript_processing_tasks[job_id]['timestamp'] = datetime.now().isoformat()
    except Exception as e:
        app_logger.error(f"Fehler im Manuskriptverarbeitungs-Thread für Job {job_id}: {e}", exc_info=True)
        with manuscript_processing_lock:
            manuscript_processing_tasks[job_id].update({
                'status': 'error', 'message': f"Manuskriptverarbeitungs-Thread abgestürzt: {str(e)}",
                'progress': 0, 'status_type': 'error', 'timestamp': datetime.now().isoformat()
            })

def run_subchapter_splitting_in_thread(job_id, params):
    try:
        app_logger.info(f"Starte Unterkapitel-Aufteilung in Thread für Job {job_id} mit Parametern: {params}")
        result = split_subchapters_api(
            input_path=params.get('input_folder'),
            output_dir=params.get('output_folder'),
            progress_callback=lambda current, total, message, status_type, item_id, cb_job_id: update_subchapter_status(cb_job_id, current, total, message, status_type, item_id),
            job_id=job_id
        )
        with subchapter_splitting_lock:
            if result and result.get("status") == "success":
                subchapter_splitting_tasks[job_id]['status'] = 'complete'
                subchapter_splitting_tasks[job_id]['message'] = result.get("message", "Unterkapitel-Aufteilung erfolgreich abgeschlossen.")
                subchapter_splitting_tasks[job_id]['output_path'] = result.get("output_path")
            else:
                subchapter_splitting_tasks[job_id]['status'] = 'error'
                subchapter_splitting_tasks[job_id]['message'] = result.get("message", "Ein unbekannter Fehler ist aufgetreten.")
            subchapter_splitting_tasks[job_id]['progress'] = 100
            subchapter_splitting_tasks[job_id]['status_type'] = result.get("status", "error")
            subchapter_splitting_tasks[job_id]['timestamp'] = datetime.now().isoformat()
    except Exception as e:
        app_logger.error(f"Fehler im Unterkapitel-Aufteilungs-Thread für Job {job_id}: {e}", exc_info=True)
        with subchapter_splitting_lock:
            subchapter_splitting_tasks[job_id].update({
                'status': 'error', 'message': f"Unterkapitel-Aufteilungs-Thread abgestürzt: {str(e)}",
                'progress': 0, 'status_type': 'error', 'timestamp': datetime.now().isoformat()
            })

def run_sentence_chunking_in_thread(job_id, params):
    try:
        app_logger.info(f"Starte Satz-Chunking in Thread für Job {job_id} mit Parametern: {params}")
        result = chunk_sentences_api(
            input_path=params.get('input_folder'),
            output_dir=params.get('output_dir'),
            sentences_per_chunk=params.get('sentences_per_chunk'),
            progress_callback=lambda current, total, message, status_type, item_id, cb_job_id: update_sentence_chunking_status(cb_job_id, current, total, message, status_type, item_id),
            job_id=job_id
        )
        with sentence_chunking_lock:
            if result and result.get("status") == "success":
                sentence_chunking_tasks[job_id]['status'] = 'complete'
                sentence_chunking_tasks[job_id]['message'] = result.get("message", "Satz-Chunking erfolgreich abgeschlossen.")
                sentence_chunking_tasks[job_id]['output_path'] = result.get("output_path")
            else:
                sentence_chunking_tasks[job_id]['status'] = 'error'
                sentence_chunking_tasks[job_id]['message'] = result.get("message", "Ein unbekannter Fehler ist aufgetreten.")
            sentence_chunking_tasks[job_id]['progress'] = 100
            sentence_chunking_tasks[job_id]['status_type'] = result.get("status", "error")
            sentence_chunking_tasks[job_id]['timestamp'] = datetime.now().isoformat()
    except Exception as e:
        app_logger.error(f"Fehler im Satz-Chunking-Thread für Job {job_id}: {e}", exc_info=True)
        with sentence_chunking_lock:
            sentence_chunking_tasks[job_id].update({
                'status': 'error', 'message': f"Satz-Chunking-Thread abgestürzt: {str(e)}",
                'progress': 0, 'status_type': 'error', 'timestamp': datetime.now().isoformat()
            })

def run_tts_formatting_in_thread(job_id, params):
    try:
        app_logger.info(f"Starte TTS-Formatierung in Thread für Job {job_id} mit Parametern: {params}")
        result = format_tts_chunks_api(
            input_folder=params.get('input_folder'),
            output_folder=params.get('output_folder'),
            progress_callback=lambda current, total, message, status_type, item_id, cb_job_id: update_tts_formatting_status(cb_job_id, current, total, message, status_type, item_id),
            job_id=job_id
        )
        with tts_formatting_lock:
            if result and result.get("status") == "success":
                tts_formatting_tasks[job_id]['status'] = 'complete'
                tts_formatting_tasks[job_id]['message'] = result.get("message", "TTS-Formatierung erfolgreich abgeschlossen.")
                tts_formatting_tasks[job_id]['output_path'] = result.get("output_path")
            else:
                tts_formatting_tasks[job_id]['status'] = 'error'
                tts_formatting_tasks[job_id]['message'] = result.get("message", "Ein unbekannter Fehler ist aufgetreten.")
            tts_formatting_tasks[job_id]['progress'] = 100
            tts_formatting_tasks[job_id]['status_type'] = result.get("status", "error")
            tts_formatting_tasks[job_id]['timestamp'] = datetime.now().isoformat()
    except Exception as e:
        app_logger.error(f"Fehler im TTS-Formatierungs-Thread für Job {job_id}: {e}", exc_info=True)
        with tts_formatting_lock:
            tts_formatting_tasks[job_id].update({
                'status': 'error', 'message': f"TTS-Formatierungs-Thread abgestürzt: {str(e)}",
                'progress': 0, 'status_type': 'error', 'timestamp': datetime.now().isoformat()
            })


# ==================== ROUTES ====================

@app.route('/')
def index():
    """Hauptseite - Jetzt mit allen dynamischen Anzeigen und Standardwerten"""
    return render_template(
        'index.html', 
        # Für Hörbuch-Generierung
        output_dir=OUTPUT_FOLDER, 
        input_dir_audio_chunks=DEFAULT_INPUT_FOLDER, # Input für Audio-Generierung
        ref_audio=DEFAULT_REF_AUDIO,
        ref_text=DEFAULT_REF_TEXT,
        language=DEFAULT_LANGUAGE,
        batch_size=DEFAULT_BATCH_SIZE,
        max_workers=DEFAULT_MAX_WORKERS,
        # Für Manuskript-Verarbeitung
        input_dir_manuskript=DEFAULT_INPUT_DIR_MANUSCRIPT, # Input für Manuskript
        output_dir_chapters=DEFAULT_OUTPUT_DIR_CHAPTERS, # Output für Manuskript
        # Für Unterkapitel-Aufteilung
        input_dir_subchapters=DEFAULT_INPUT_DIR_SUBCHAPTERS, # Input für Unterkapitel
        output_dir_subchapters=DEFAULT_OUTPUT_DIR_SUBCHAPTERS, # Output für Unterkapitel
        # Für Satz-Chunking
        input_dir_sentence_chunks=DEFAULT_INPUT_DIR_SENTENCE_CHUNKS, # Input für Satz-Chunks
        output_dir_sentence_chunks=DEFAULT_OUTPUT_DIR_SENTENCE_CHUNKS, # Output für Satz-Chunks
        sentences_per_chunk=DEFAULT_SENTENCES_PER_CHUNK,
        # Für TTS-Formatierung
        input_dir_tts_format=DEFAULT_INPUT_FOLDER_FORMAT_TTS, # Input für TTS-Formatierung
        output_dir_tts_format=DEFAULT_OUTPUT_FOLDER_FORMAT_TTS # Output für TTS-Formatierung
    )

@app.route('/test')
def test():
    """Einfache Test-Route"""
    return "<h1>Test erfolgreich!</h1><p>Flask funktioniert.</p>"

# ==================== API ROUTES ====================

@app.route('/api/scan', methods=['POST'])
def scan_directory():
    """Scannt einen Ordner nach .txt Dateien"""
    data = request.json
    directory = data.get('directory', '')
    
    if not directory:
        return jsonify({'error': 'Kein Verzeichnis angegeben.'}), 400
    
    if not os.path.isabs(directory):
        directory = os.path.abspath(os.path.join(BASE_DIR, directory))

    if not os.path.exists(directory):
        return jsonify({'error': f"Ordner '{directory}' nicht gefunden."}), 400
    
    if not os.path.isdir(directory):
        return jsonify({'error': f"'{directory}' ist kein Verzeichnis."}), 400

    files = []
    try:
        for filename in sorted(os.listdir(directory)):
            filepath = os.path.join(directory, filename)
            if os.path.isfile(filepath) and filename.endswith('.txt'):
                size = os.path.getsize(filepath)
                size_str = f"{size} B" if size < 1024 else f"{size/1024:.1f} KB"
                files.append({
                    'name': filename,
                    'size': size_str,
                    'path': filepath
                })
    except Exception as e:
        app_logger.error(f"Fehler beim Scannen von Verzeichnis {directory}: {e}", exc_info=True)
        return jsonify({'error': str(e)}), 500
    
    return jsonify({'files': files})

@app.route('/api/scan_docx', methods=['POST'])
def scan_docx_directory():
    """Scannt einen Ordner nach .docx Dateien"""
    data = request.json
    directory = data.get('directory', '')
    
    if not directory:
        return jsonify({'error': 'Kein Verzeichnis angegeben.'}), 400
    
    if not os.path.isabs(directory):
        directory = os.path.abspath(os.path.join(BASE_DIR, directory))

    if not os.path.exists(directory):
        return jsonify({'error': f"Ordner '{directory}' nicht gefunden."}), 400
    
    if not os.path.isdir(directory):
        return jsonify({'error': f"'{directory}' ist kein Verzeichnis."}), 400

    files = []
    try:
        for filename in sorted(os.listdir(directory)):
            filepath = os.path.join(directory, filename)
            if os.path.isfile(filepath) and filename.endswith('.docx'):
                size = os.path.getsize(filepath)
                size_str = f"{size} B" if size < 1024 else f"{size/1024:.1f} KB"
                files.append({
                    'name': filename,
                    'size': size_str,
                    'path': filepath
                })
    except Exception as e:
        app_logger.error(f"Fehler beim Scannen von Verzeichnis {directory} nach DOCX: {e}", exc_info=True)
        return jsonify({'error': str(e)}), 500
    
    return jsonify({'files': files})


@app.route('/api/start_generation', methods=['POST'])
def start_generation_task():
    data = request.json
    
    required_params = ['input_folder', 'output_dir', 'ref_audio', 'ref_text', 'language', 'batch_size', 'max_workers', 'specific_chunk_paths']
    if not all(param in data for param in required_params):
        missing_params = [param for param in required_params if param not in data]
        app_logger.error(f"Fehlende Parameter für Audio-Generierung: {', '.join(missing_params)}")
        return jsonify({"status": "error", "message": f"Fehlende Parameter: {', '.join(missing_params)}"}), 400

    job_id = str(uuid.uuid4())
    
    with generation_lock:
        generation_tasks[job_id] = {
            'status': 'pending', 'progress': 0, 'message': 'Generierung wird gestartet...',
            'current_chunk': '', 'total_chunks': 0, 'status_type': 'info',
            'timestamp': datetime.now().isoformat()
        }
    
    thread = threading.Thread(target=run_generation_in_thread, args=(job_id, data))
    thread.daemon = True 
    thread.start()
    
    app_logger.info(f"Generierungsaufgabe {job_id} gestartet.")
    return jsonify({"status": "success", "message": "Generierung gestartet.", "job_id": job_id})


@app.route('/api/get_generation_status/<job_id>', methods=['GET'])
def get_generation_status(job_id):
    with generation_lock:
        status = generation_tasks.get(job_id)
        if status:
            return jsonify(status)
        return jsonify({"status": "error", "message": "Job-ID nicht gefunden."}), 404

@app.route('/api/start_manuscript_processing', methods=['POST'])
def start_manuscript_processing_task():
    data = request.json
    
    required_params = ['input_docx_path', 'output_folder']
    if not all(param in data for param in required_params):
        missing_params = [param for param in required_params if param not in data]
        app_logger.error(f"Fehlende Parameter für Manuskriptverarbeitung: {', '.join(missing_params)}")
        return jsonify({"status": "error", "message": f"Fehlende Parameter: {', '.join(missing_params)}"}), 400

    job_id = str(uuid.uuid4())
    
    with manuscript_processing_lock:
        manuscript_processing_tasks[job_id] = {
            'status': 'pending', 'progress': 0, 'message': 'Manuskriptverarbeitung wird gestartet...',
            'current_item': '', 'total_items': 0, 'status_type': 'info',
            'timestamp': datetime.now().isoformat()
        }
    
    thread = threading.Thread(target=run_manuscript_processing_in_thread, args=(job_id, data))
    thread.daemon = True 
    thread.start()
    
    app_logger.info(f"Manuskriptverarbeitungsaufgabe {job_id} gestartet.")
    return jsonify({"status": "success", "message": "Manuskriptverarbeitung gestartet.", "job_id": job_id})

@app.route('/api/get_manuscript_status/<job_id>', methods=['GET'])
def get_manuscript_status(job_id):
    with manuscript_processing_lock:
        status = manuscript_processing_tasks.get(job_id)
        if status:
            return jsonify(status)
        return jsonify({"status": "error", "message": "Job-ID nicht gefunden."}), 404

@app.route('/api/start_subchapter_splitting', methods=['POST'])
def start_subchapter_splitting_task():
    data = request.json
    
    required_params = ['input_folder', 'output_folder']
    if not all(param in data for param in required_params):
        missing_params = [param for param in required_params if param not in data]
        app_logger.error(f"Fehlende Parameter für Unterkapitel-Aufteilung: {', '.join(missing_params)}")
        return jsonify({"status": "error", "message": f"Fehlende Parameter: {', '.join(missing_params)}"}), 400

    job_id = str(uuid.uuid4())
    
    with subchapter_splitting_lock:
        subchapter_splitting_tasks[job_id] = {
            'status': 'pending', 'progress': 0, 'message': 'Unterkapitel-Aufteilung wird gestartet...',
            'current_item': '', 'total_items': 0, 'status_type': 'info',
            'timestamp': datetime.now().isoformat()
        }
    
    thread = threading.Thread(target=run_subchapter_splitting_in_thread, args=(job_id, data))
    thread.daemon = True 
    thread.start()
    
    app_logger.info(f"Unterkapitel-Aufteilungsaufgabe {job_id} gestartet.")
    return jsonify({"status": "success", "message": "Unterkapitel-Aufteilung gestartet.", "job_id": job_id})

@app.route('/api/get_subchapter_status/<job_id>', methods=['GET'])
def get_subchapter_status(job_id):
    with subchapter_splitting_lock:
        status = subchapter_splitting_tasks.get(job_id)
        if status:
            return jsonify(status)
        return jsonify({"status": "error", "message": "Job-ID nicht gefunden."}), 404

@app.route('/api/start_sentence_chunking', methods=['POST'])
def start_sentence_chunking_task():
    data = request.json
    
    required_params = ['input_folder', 'output_folder', 'sentences_per_chunk']
    if not all(param in data for param in required_params):
        missing_params = [param for param in required_params if param not in data]
        app_logger.error(f"Fehlende Parameter für Satz-Chunking: {', '.join(missing_params)}")
        return jsonify({"status": "error", "message": f"Fehlende Parameter: {', '.join(missing_params)}"}), 400

    job_id = str(uuid.uuid4())
    
    with sentence_chunking_lock:
        sentence_chunking_tasks[job_id] = {
            'status': 'pending', 'progress': 0, 'message': 'Satz-Chunking wird gestartet...',
            'current_item': '', 'total_items': 0, 'status_type': 'info',
            'timestamp': datetime.now().isoformat()
        }
    
    thread = threading.Thread(target=run_sentence_chunking_in_thread, args=(job_id, data))
    thread.daemon = True 
    thread.start()
    
    app_logger.info(f"Satz-Chunking-Aufgabe {job_id} gestartet.")
    return jsonify({"status": "success", "message": "Satz-Chunking gestartet.", "job_id": job_id})

@app.route('/api/get_sentence_chunking_status/<job_id>', methods=['GET'])
def get_sentence_chunking_status(job_id):
    with sentence_chunking_lock:
        status = sentence_chunking_tasks.get(job_id)
        if status:
            return jsonify(status)
        return jsonify({"status": "error", "message": "Job-ID nicht gefunden."}), 404

@app.route('/api/start_tts_formatting', methods=['POST'])
def start_tts_formatting_task():
    data = request.json
    
    required_params = ['input_folder', 'output_folder']
    if not all(param in data for param in required_params):
        missing_params = [param for param in required_params if param not in data]
        app_logger.error(f"Fehlende Parameter für TTS-Formatierung: {', '.join(missing_params)}")
        return jsonify({"status": "error", "message": f"Fehlende Parameter: {', '.join(missing_params)}"}), 400

    job_id = str(uuid.uuid4())
    
    with tts_formatting_lock:
        tts_formatting_tasks[job_id] = {
            'status': 'pending', 'progress': 0, 'message': 'TTS-Formatierung wird gestartet...',
            'current_item': '', 'total_items': 0, 'status_type': 'info',
            'timestamp': datetime.now().isoformat()
        }
    
    thread = threading.Thread(target=run_tts_formatting_in_thread, args=(job_id, data))
    thread.daemon = True 
    thread.start()
    
    app_logger.info(f"TTS-Formatierungs-Aufgabe {job_id} gestartet.")
    return jsonify({"status": "success", "message": "TTS-Formatierung gestartet.", "job_id": job_id})

@app.route('/api/get_tts_formatting_status/<job_id>', methods=['GET'])
def get_tts_formatting_status(job_id):
    with tts_formatting_lock:
        status = tts_formatting_tasks.get(job_id)
        if status:
            return jsonify(status)
        return jsonify({"status": "error", "message": "Job-ID nicht gefunden."}), 404


@app.route('/api/list_text_segments', methods=['POST'])
def list_text_segments():
    data = request.json
    directory = data.get('directory', DEFAULT_OUTPUT_DIR_CHAPTERS)
    
    if not directory:
        return jsonify({'error': 'Kein Verzeichnis angegeben.'}), 400
    
    if not os.path.isabs(directory):
        directory = os.path.abspath(os.path.join(BASE_DIR, directory))

    if not os.path.exists(directory):
        return jsonify({'error': f"Ordner '{directory}' nicht gefunden."}), 400
    
    if not os.path.isdir(directory):
        return jsonify({'error': f"'{directory}' ist kein Verzeichnis."}), 400

    files = []
    try:
        for filename in sorted(os.listdir(directory)):
            filepath = os.path.join(directory, filename)
            if os.path.isfile(filepath) and filename.endswith('.txt'):
                size = os.path.getsize(filepath)
                size_str = f"{size} B" if size < 1024 else f"{size/1024:.1f} KB"
                files.append({
                    'name': filename,
                    'size': size_str,
                    'path': filepath
                })
    except Exception as e:
        app_logger.error(f"Fehler beim Auflisten von Textsegmenten in {directory}: {e}", exc_info=True)
        return jsonify({'error': str(e)}), 500
    
    return jsonify({'files': files})

@app.route('/api/get_text_segment_content', methods=['POST'])
def get_text_segment_content():
    data = request.json
    filepath = data.get('file_path', '')
    
    if not filepath:
        return jsonify({'error': 'Kein Dateipfad angegeben.'}), 400

    if not os.path.isabs(filepath):
        filepath = os.path.abspath(os.path.join(BASE_DIR, filepath))

    if not os.path.exists(filepath) or not os.path.isfile(filepath):
        return jsonify({'error': f"Datei '{filepath}' nicht gefunden oder kein gültiger Dateipfad."}), 400
    
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        return jsonify({'content': content})
    except Exception as e:
        app_logger.error(f"Fehler beim Lesen von Datei {filepath}: {e}", exc_info=True)
        return jsonify({'error': str(e)}), 500

@app.route('/api/save_text_segment_content', methods=['POST'])
def save_text_segment_content():
    data = request.json
    filepath = data.get('file_path', '')
    content = data.get('content', '')

    if not filepath:
        return jsonify({'error': 'Kein Dateipfad angegeben.'}), 400

    if not os.path.isabs(filepath):
        filepath = os.path.abspath(os.path.join(BASE_DIR, filepath))
    
    if not filepath.startswith(BASE_DIR):
        return jsonify({'error': 'Zugriff außerhalb des Projektverzeichnisses nicht erlaubt.'}), 403

    if not os.path.exists(os.path.dirname(filepath)):
        return jsonify({'error': f"Verzeichnis für Datei '{filepath}' existiert nicht."}), 400

    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        return jsonify({'status': 'success', 'message': f"Datei '{os.path.basename(filepath)}' erfolgreich gespeichert."})
    except Exception as e:
        app_logger.error(f"Fehler beim Speichern von Datei {filepath}: {e}", exc_info=True)
        return jsonify({'error': str(e)}), 500


# ==================== MAIN ====================
if __name__ == '__main__':
    print("=" * 60)
    print("🎧 AI Hörbuch Studio - Web GUI")
    print("=" * 60)
    print("🌐 URL: http://localhost:5000")
    print("🌐 Test: http://localhost:5000/test")
    print("=" * 60)
    print("Drücke Ctrl+C zum Beenden")
    print("=" * 60)
    
    # Stelle sicher, dass die notwendigen Ordner beim Start existieren
    app_logger.info("Stelle sicher, dass benötigte Ordner existieren.")
    os.makedirs(DEFAULT_INPUT_DIR_MANUSCRIPT, exist_ok=True)
    os.makedirs(DEFAULT_OUTPUT_DIR_CHAPTERS, exist_ok=True)
    os.makedirs(DEFAULT_INPUT_DIR_SUBCHAPTERS, exist_ok=True)
    os.makedirs(DEFAULT_OUTPUT_DIR_SUBCHAPTERS, exist_ok=True)
    os.makedirs(DEFAULT_INPUT_DIR_SENTENCE_CHUNKS, exist_ok=True)
    os.makedirs(DEFAULT_OUTPUT_DIR_SENTENCE_CHUNKS, exist_ok=True)
    os.makedirs(DEFAULT_INPUT_FOLDER_FORMAT_TTS, exist_ok=True)
    os.makedirs(DEFAULT_OUTPUT_FOLDER_FORMAT_TTS, exist_ok=True)
    os.makedirs(DEFAULT_INPUT_FOLDER, exist_ok=True)
    os.makedirs(os.path.dirname(DEFAULT_REF_AUDIO), exist_ok=True)
    os.makedirs(OUTPUT_FOLDER, exist_ok=True)

    # Stelle sicher, dass der Template-Ordner existiert.
    app_logger.info(f"Stelle sicher, dass der Template-Ordner '{app.template_folder}' existiert.")
    os.makedirs(app.template_folder, exist_ok=True)
    
    # Stelle sicher, dass der Static-Ordner existiert (für die neue JS-Datei)
    app_logger.info(f"Stelle sicher, dass der Static-Ordner '{app.static_folder}' existiert.")
    os.makedirs(os.path.join(app.static_folder, 'js'), exist_ok=True)

    # --- HTML Template Inhalt (Wird in index.html geschrieben) ---
    # Dieses HTML verwendet Jinja2-Platzhalter für die Initialwerte.
    html_template_content = '''<!DOCTYPE html>
<html lang="de">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🎧 AI Hörbuch Studio</title>
    <style>
        body { font-family: Arial, sans-serif; padding: 20px; background-color: #f4f4f4; color: #333; }
        .container { max-width: 1200px; margin: 20px auto; background: white; padding: 25px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); display: flex; flex-wrap: wrap; gap: 20px; }
        h1, h2 { color: #0056b3; width: 100%; margin-bottom: 20px; }
        .section-card { flex: 1 1 calc(33% - 20px); min-width: 300px; border: 1px solid #ddd; padding: 20px; border-radius: 8px; background-color: #f9f9f9; display: flex; flex-direction: column; }
        .text-editor { flex: 2; min-width: 400px; }
        .form-group { margin-bottom: 15px; }
        label { display: block; margin-bottom: 5px; font-weight: bold; }
        input[type="text"], input[type="number"], select, textarea {
            width: calc(100% - 22px); padding: 10px; border: 1px solid #ddd; border-radius: 4px;
        }
        textarea { resize: vertical; min-height: 80px; max-height: 300px; }
        button {
            background-color: #007bff; color: white; padding: 10px 15px; border: none; border-radius: 4px; cursor: pointer;
            margin-right: 10px; margin-top: 5px;
        }
        button:hover { background-color: #0056b3; }
        .status-box { background-color: #e9ecef; padding: 15px; border-radius: 4px; margin-top: 20px; width: 100%; }
        .progress-bar-container { width: 100%; background-color: #e0e0e0; border-radius: 5px; margin-top: 10px; }
        .progress-bar {
            width: 0%; height: 20px; background-color: #28a745; border-radius: 5px; text-align: center;
            color: white; line-height: 20px; transition: width 0.5s;
        }
        .file-list-container { max-height: 300px; overflow-y: scroll; border: 1px solid #eee; padding: 10px; border-radius: 4px; background-color: #fafafa; margin-top: 10px; }
        .file-item { padding: 5px 0; border-bottom: 1px dashed #eee; cursor: pointer; }
        .file-item:hover { background-color: #e0f2f7; }
        .file-item.selected { background-color: #cce7ff; font-weight: bold; }
        .file-item:last-child { border-bottom: none; }
        .status-message.error { color: red; font-weight: bold; }
        .status-message.warning { color: orange; }
        .status-message.success { color: green; }
        .status-message.info { color: #007bff; }
        .text-editor textarea { width: calc(100% - 20px); min-height: 400px; border: 1px solid #eee; padding: 10px; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🎧 AI Hörbuch Studio</h1>
        
        <!-- Manuskript Verarbeitung Sektion -->
        <div class="section-card">
            <h2>📄 1. Manuskript Verarbeitung</h2>
            <div class="form-group">
                <label for="manuscriptInputFolder">Input Ordner (.docx)</label>
                <input type="text" id="manuscriptInputFolder" value="{{ input_dir_manuskript }}">
                <button onclick="scanManuscriptFolder()">Scannen DOCX</button>
                <div id="manuscriptFileListContainer" class="file-list-container" style="display:none;"></div>
            </div>
            <div class="form-group">
                <label for="manuscriptOutputFile">DOCX Datei auswählen</label>
                <input type="text" id="manuscriptOutputFile" placeholder="Pfad zur .docx Datei">
            </div>
            <div class="form-group">
                <label for="chaptersOutputFolder">Output Ordner (Kapiteltexte)</label>
                <input type="text" id="chaptersOutputFolder" value="{{ output_dir_chapters }}">
            </div>
            <button onclick="startManuscriptProcessing()">Manuskript Verarbeiten</button>

            <div class="status-box">
                <h3>Status: DOCX zu Kapiteln</h3>
                <div id="manuscriptStatus">Bereit.</div>
                <div class="progress-bar-container">
                    <div id="manuscriptProgressBar" class="progress-bar" style="width: 0%;">0%</div>
                </div>
                <div id="manuscriptCurrentItemInfo" style="margin-top: 10px; font-size: 0.9em; color: #555;"></div>
                <div id="manuscriptErrorMessage" class="status-message error" style="margin-top: 10px;"></div>
            </div>
        </div>

        <!-- Unterkapitel Aufteilung Sektion -->
        <div class="section-card">
            <h2>✂️ 2. Unterkapitel Aufteilung</h2>
            <div class="form-group">
                <label for="subchapterInputFolder">Input Ordner (Kapiteltexte)</label>
                <input type="text" id="subchapterInputFolder" value="{{ input_dir_subchapters }}">
                <button onclick="scanSubchapterInputFolder()">Scannen TXT</button>
                <div id="subchapterInputFileListContainer" class="file-list-container" style="display:none;"></div>
            </div>
            <div class="form-group">
                <label for="subchaptersOutputFolder">Output Ordner (Unterkapiteltexte)</label>
                <input type="text" id="subchaptersOutputFolder" value="{{ output_dir_subchapters }}">
            </div>
            <button onclick="startSubchapterSplitting()">Unterkapitel Aufteilen</button>

            <div class="status-box">
                <h3>Status: Kapitel zu Unterkapitel</h3>
                <div id="subchapterStatus">Bereit.</div>
                <div class="progress-bar-container">
                    <div id="subchapterProgressBar" class="progress-bar" style="width: 0%;">0%</div>
                </div>
                <div id="subchapterCurrentItemInfo" style="margin-top: 10px; font-size: 0.9em; color: #555;"></div>
                <div id="subchapterErrorMessage" class="status-message error" style="margin-top: 10px;"></div>
            </div>
        </div>

        <!-- Satz-Chunking Sektion -->
        <div class="section-card">
            <h2>📝 3. Satz-Chunking</h2>
            <div class="form-group">
                <label for="sentenceChunkingInputFolder">Input Ordner (Kapitel/Unterkapitel)</label>
                <input type="text" id="sentenceChunkingInputFolder" value="{{ input_dir_sentence_chunks }}">
                <button onclick="scanSentenceChunkingInputFolder()">Scannen TXT</button>
                <div id="sentenceChunkingInputFileListContainer" class="file-list-container" style="display:none;"></div>
            </div>
            <div class="form-group">
                <label for="sentenceChunkingOutputFolder">Output Ordner (Satz-Chunks)</label>
                <input type="text" id="sentenceChunkingOutputFolder" value="{{ output_dir_sentence_chunks }}">
            </div>
            <div class="form-group">
                <label for="sentencesPerChunk">Sätze pro Chunk</label>
                <input type="number" id="sentencesPerChunk" value="{{ sentences_per_chunk }}" min="1">
            </div>
            <button onclick="startSentenceChunking()">Satz-Chunking Starten</button>

            <div class="status-box">
                <h3>Status: Text zu Satz-Chunks</h3>
                <div id="sentenceChunkingStatus">Bereit.</div>
                <div class="progress-bar-container">
                    <div id="sentenceChunkingProgressBar" class="progress-bar" style="width: 0%;">0%</div>
                </div>
                <div id="sentenceChunkingCurrentItemInfo" style="margin-top: 10px; font-size: 0.9em; color: #555;"></div>
                <div id="sentenceChunkingErrorMessage" class="status-message error" style="margin-top: 10px;"></div>
            </div>
        </div>

        <!-- TTS Formatierung Sektion -->
        <div class="section-card">
            <h2>✨ 4. TTS Formatierung</h2>
            <div class="form-group">
                <label for="ttsFormatInputFolder">Input Ordner (Satz-Chunks)</label>
                <input type="text" id="ttsFormatInputFolder" value="{{ input_dir_tts_format }}">
                <button onclick="scanTtsFormatInputFolder()">Scannen TXT</button>
                <div id="ttsFormatInputFileListContainer" class="file-list-container" style="display:none;"></div>
            </div>
            <div class="form-group">
                <label for="ttsFormatOutputFolder">Output Ordner (TTS-Ready Chunks)</label>
                <input type="text" id="ttsFormatOutputFolder" value="{{ output_dir_tts_format }}">
            </div>
            <button onclick="startTtsFormatting()">TTS Formatieren</button>

            <div class="status-box">
                <h3>Status: Chunks zu TTS-Ready</h3>
                <div id="ttsFormattingStatus">Bereit.</div>
                <div class="progress-bar-container">
                    <div id="ttsFormattingProgressBar" class="progress-bar" style="width: 0%;">0%</div>
                </div>
                <div id="ttsFormattingCurrentItemInfo" style="margin-top: 10px; font-size: 0.9em; color: #555;"></div>
                <div id="ttsFormattingErrorMessage" class="status-message error" style="margin-top: 10px;"></div>
            </div>
        </div>

        <!-- Text Segment Bearbeitung Sektion -->
        <div class="section-card text-editor">
            <h2>📝 Text Segment Editor</h2>
            <div class="form-group">
                <label for="segmentsFolder">Ordner der Textsegmente</label>
                <input type="text" id="segmentsFolder" value="{{ output_dir_chapters }}">
                <button onclick="listSegments()">Segmente Laden</button>
            </div>
            <div id="segmentListContainer" class="file-list-container" style="min-height: 200px;"></div>
            <textarea id="segmentContent" style="margin-top: 15px;"></textarea>
            <button onclick="saveSegmentContent()">Änderungen Speichern</button>
            <div id="segmentEditorMessage" class="status-message" style="margin-top: 10px;"></div>
        </div>

        <!-- Hörbuch Generierung Sektion -->
        <div class="section-card">
            <h2>🎤 5. Hörbuch Generierung</h2>
            <div class="form-group">
                <label for="inputFolder">Input Ordner (TTS-Ready Chunks)</label>
                <input type="text" id="inputFolder" value="{{ input_dir_audio_chunks }}">
                <button onclick="scanAudioInputFolder()">Scannen Chunks</button>
                <button onclick="selectAllAudioChunks()">Alle auswählen</button>
                <button onclick="deselectAllAudioChunks()">Alle abwählen</button>
                <div id="audioChunkFileListContainer" class="file-list-container" style="min-height: 200px;"></div>
            </div>
            <div class="form-group">
                <label for="outputDir">Output Ordner (Audio)</label>
                <input type="text" id="outputDir" value="{{ output_dir }}">
            </div>
            <div class="form-group">
                <label for="refAudio">Referenz Audio (.wav)</label>
                <input type="text" id="refAudio" value="{{ ref_audio }}">
            </div>
            <div class="form-group">
                <label for="refText">Referenz Text (für Sprachklon)</label>
                <textarea id="refText">{{ ref_text }}</textarea>
            </div>
            <div class="form-group">
                <label for="language">Sprache</label>
                <select id="language">
                    <option value="German" {% if language == 'German' %}selected{% endif %}>Deutsch</option>
                    <option value="English" {% if language == 'English' %}selected{% endif %}>English</option>
                </select>
            </div>
            <div class="form-group">
                <label for="batchSize">Batch Größe (parallele Chunks)</label>
                <input type="number" id="batchSize" value="{{ batch_size }}" min="1">
            </div>
            <div class="form-group">
                <label for="maxWorkers">Max Workers (Threads)</label>
                <input type="number" id="maxWorkers" value="{{ max_workers }}" min="1">
            </div>
            <button onclick="startGeneration()">Generierung Starten</button>
            <button onclick="clearAudioStatus()">Status Audio löschen</button>

            <div class="status-box">
                <h3>Audio Status</h3>
                <div id="generationStatus">Bereit.</div>
                <div class="progress-bar-container">
                    <div id="progressBar" class="progress-bar" style="width: 0%;">0%</div>
                </div>
                <div id="currentChunkInfo" style="margin-top: 10px; font-size: 0.9em; color: #555;"></div>
                <div id="audioErrorMessage" class="status-message error" style="margin-top: 10px;"></div>
            </div>
        </div>
    </div>

    <!-- WICHTIG: Das JavaScript wird jetzt in einer separaten Datei geladen -->
    <script src="{{ url_for('static', filename='js/script.js') }}"></script>
</body>
</html>'''

    # Schreibe den HTML-Template-Inhalt in die Datei index.html
    html_file_path = os.path.join(app.template_folder, 'index.html')
    with open(html_file_path, 'w', encoding='utf-8') as f:
        f.write(html_template_content)
    app_logger.info(f"✅ HTML-Template 'index.html' im Ordner 'templates/' erstellt/aktualisiert.")

    # --- JavaScript-Inhalt (Wird in script.js geschrieben) ---
    # Dies ist reines JavaScript und enthält KEINE Jinja2- oder f-string-Syntax.
    js_content = '''
// ======================================
// Globale Variablen für Status
// ======================================
let currentAudioJobId = null;
let audioStatusInterval = null;
let currentManuscriptJobId = null;
let manuscriptStatusInterval = null;
let currentSubchapterJobId = null;
let subchapterStatusInterval = null;
let currentSentenceChunkingJobId = null;
let sentenceChunkingStatusInterval = null;
let currentTtsFormattingJobId = null;
let ttsFormattingStatusInterval = null;

let selectedSegmentFilePath = null; // Für den Text-Editor
let selectedSegmentElement = null; // Um das ausgewählte Element zu markieren
let availableAudioChunks = []; // Speichert die Liste der gescannten Chunks für die Auswahl

// ======================================
// Helper Funktionen
// ======================================
function showMessage(targetId, msg, type = 'info') {
    const statusDiv = document.getElementById(targetId);
    const errorDiv = document.getElementById(targetId.replace('Status', 'ErrorMessage'));
    statusDiv.innerHTML = `<span class="status-message ${type}">${msg}</span>`;
    if (errorDiv) {
        if (type === 'error') {
            errorDiv.innerHTML = msg;
        } else {
            errorDiv.innerHTML = '';
        }
    }
}

function updateProgressBar(progressBarId, progress, currentInfoId, currentItem, currentCount, totalCount) {
    const progressBar = document.getElementById(progressBarId);
    const currentInfo = document.getElementById(currentInfoId);
    
    progressBar.style.width = `${progress}%`;
    progressBar.innerText = `${progress}%`;
    if (currentInfo) {
        let infoText = ``;
        if (currentItem) {
            infoText += `Verarbeite: ${currentItem} `;
        }
        if (totalCount > 0) {
            infoText += `(${currentCount || 0} / ${totalCount || 0})`;
        }
        currentInfo.innerText = infoText.trim();
    }
}

// ======================================
// Manuskript Verarbeitung (DOCX zu Kapiteln)
// ======================================
async function scanManuscriptFolder() {
    const inputFolder = document.getElementById('manuscriptInputFolder').value;
    showMessage('manuscriptStatus', 'Scanne Ordner nach .docx Dateien...', 'info');
    const fileListContainer = document.getElementById('manuscriptFileListContainer');
    fileListContainer.style.display = 'block';
    fileListContainer.innerHTML = 'Lade Dateien...';

    try {
        const response = await fetch('/api/scan_docx', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ directory: inputFolder })
        });
        const data = await response.json();

        if (response.ok) {
            fileListContainer.innerHTML = '<strong>Gefundene DOCX Dateien:</strong><br>';
            if (data.files.length > 0) {
                data.files.forEach(file => {
                    fileListContainer.innerHTML += `<div class="file-item" onclick="selectManuscriptFile('${file.path}')">${file.name} (${file.size})</div>`;
                });
                showMessage('manuscriptStatus', `Ordner erfolgreich gescannt. ${data.files.length} DOCX Dateien gefunden.`, 'success');
            } else {
                fileListContainer.innerHTML += `<div>Keine .docx Dateien im Ordner gefunden.</div>`;
                showMessage('manuscriptStatus', `Keine .docx Dateien im Ordner gefunden.`, 'warning');
            }
        } else {
            showMessage('manuscriptStatus', `Fehler beim Scannen: ${data.error}`, 'error');
            fileListContainer.innerHTML = `Fehler: ${data.error}`;
        }
    } catch (error) {
        showMessage('manuscriptStatus', `Netzwerkfehler beim Scannen: ${error}`, 'error');
        fileListContainer.innerHTML = `Netzwerkfehler: ${error}`;
    }
}

function selectManuscriptFile(filePath) {
    document.getElementById('manuscriptOutputFile').value = filePath;
    const items = document.querySelectorAll('#manuscriptFileListContainer .file-item');
    items.forEach(item => {
        if (item.getAttribute('onclick').includes(filePath)) { 
            item.classList.add('selected');
        } else {
            item.classList.remove('selected');
        }
    });
}

async function startManuscriptProcessing() {
    const inputDocxPath = document.getElementById('manuscriptOutputFile').value;
    const outputFolder = document.getElementById('chaptersOutputFolder').value;

    if (!inputDocxPath) {
        showMessage('manuscriptStatus', 'Bitte wählen Sie eine .docx Datei aus.', 'warning');
        return;
    }

    showMessage('manuscriptStatus', 'Manuskriptverarbeitung wird gestartet...', 'info');
    updateProgressBar('manuscriptProgressBar', 0, 'manuscriptCurrentItemInfo', '', 0, 0);

    try {
        const response = await fetch('/api/start_manuscript_processing', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                input_docx_path: inputDocxPath,
                output_folder: outputFolder
            })
        });
        const data = await response.json();

        if (response.ok && data.status === 'success') {
            currentManuscriptJobId = data.job_id;
            showMessage('manuscriptStatus', `Manuskriptverarbeitung gestartet. Job-ID: ${currentManuscriptJobId}`, 'info');
            if (manuscriptStatusInterval) clearInterval(manuscriptStatusInterval);
            manuscriptStatusInterval = setInterval(getManuscriptProcessingStatus, 1000);
        } else {
            showMessage('manuscriptStatus', `Fehler beim Starten der Verarbeitung: ${data.message}`, 'error');
        }
    } catch (error) {
        showMessage('manuscriptStatus', `Netzwerkfehler beim Starten der Verarbeitung: ${error}`, 'error');
    }
}

async function getManuscriptProcessingStatus() {
    if (!currentManuscriptJobId) return;

    try {
        const response = await fetch(`/api/get_manuscript_status/${currentManuscriptJobId}`);
        const data = await response.json();

        if (response.ok && data.status) {
            showMessage('manuscriptStatus', data.message, data.status_type);
            updateProgressBar('manuscriptProgressBar', data.progress, 'manuscriptCurrentItemInfo', data.current_item, data.current || 0, data.total_items || 0);
            
            if (data.status === 'complete' || data.status === 'error' || data.status === 'warning') {
                clearInterval(manuscriptStatusInterval);
                manuscriptStatusInterval = null;
                currentManuscriptJobId = null;
                if (data.status === 'complete') {
                     showMessage('manuscriptStatus', `Verarbeitung abgeschlossen. Output: ${data.output_path || 'N/A'}`, 'success');
                     listSegments(); // Segmente im Editor neu laden
                     document.getElementById('subchapterInputFolder').value = data.output_path; // Nächsten Input aktualisieren
                }
            }
        } else {
            showMessage('manuscriptStatus', `Fehler beim Abrufen des Status: ${data.message}`, 'error');
            clearInterval(manuscriptStatusInterval);
            manuscriptStatusInterval = null;
            currentManuscriptJobId = null;
        }
    } catch (error) {
        showMessage('manuscriptStatus', `Netzwerkfehler beim Status-Update: ${error}`, 'error');
        clearInterval(manuscriptStatusInterval);
        manuscriptStatusInterval = null;
        currentManuscriptJobId = null;
    }
}

function clearManuscriptStatus() {
    clearInterval(manuscriptStatusInterval);
    manuscriptStatusInterval = null;
    currentManuscriptJobId = null;
    document.getElementById('manuscriptStatus').innerText = 'Bereit.';
    document.getElementById('manuscriptProgressBar').style.width = '0%';
    document.getElementById('manuscriptProgressBar').innerText = '0%';
    document.getElementById('manuscriptCurrentItemInfo').innerText = '';
    document.getElementById('manuscriptErrorMessage').innerText = '';
    document.getElementById('manuscriptFileListContainer').style.display = 'none';
    document.getElementById('manuscriptOutputFile').value = '';
}

// ======================================
// Unterkapitel Aufteilung
// ======================================
async function scanSubchapterInputFolder() {
    const inputFolder = document.getElementById('subchapterInputFolder').value;
    showMessage('subchapterStatus', 'Scanne Ordner nach Kapiteltexten...', 'info');
    const fileListContainer = document.getElementById('subchapterInputFileListContainer');
    fileListContainer.style.display = 'block';
    fileListContainer.innerHTML = 'Lade Dateien...';

    try {
        const response = await fetch('/api/scan', { // Wiederverwendung der /api/scan Route
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ directory: inputFolder })
        });
        const data = await response.json();

        if (response.ok) {
            fileListContainer.innerHTML = '<strong>Gefundene Kapitel-TXT Dateien:</strong><br>';
            if (data.files.length > 0) {
                data.files.forEach(file => {
                    fileListContainer.innerHTML += `<div class="file-item">${file.name} (${file.size})</div>`;
                });
                showMessage('subchapterStatus', `Ordner erfolgreich gescannt. ${data.files.length} Kapiteldateien gefunden.`, 'success');
            } else {
                fileListContainer.innerHTML += `<div>Keine .txt Dateien im Ordner gefunden.</div>`;
                showMessage('subchapterStatus', `Keine .txt Dateien im Ordner gefunden.`, 'warning');
            }
        } else {
            showMessage('subchapterStatus', `Fehler beim Scannen: ${data.error}`, 'error');
            fileListContainer.innerHTML = `Fehler: ${data.error}`;
        }
    } catch (error) {
        showMessage('subchapterStatus', `Netzwerkfehler beim Scannen: ${error}`, 'error');
        fileListContainer.innerHTML = `Netzwerkfehler: ${error}`;
    }
}

async function startSubchapterSplitting() {
    const inputFolder = document.getElementById('subchapterInputFolder').value;
    const outputFolder = document.getElementById('subchaptersOutputFolder').value;

    showMessage('subchapterStatus', 'Unterkapitel-Aufteilung wird gestartet...', 'info');
    updateProgressBar('subchapterProgressBar', 0, 'subchapterCurrentItemInfo', '', 0, 0);

    try {
        const response = await fetch('/api/start_subchapter_splitting', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                input_folder: inputFolder,
                output_folder: outputFolder
            })
        });
        const data = await response.json();

        if (response.ok && data.status === 'success') {
            currentSubchapterJobId = data.job_id;
            showMessage('subchapterStatus', `Unterkapitel-Aufteilung gestartet. Job-ID: ${currentSubchapterJobId}`, 'info');
            if (subchapterStatusInterval) clearInterval(subchapterStatusInterval);
            subchapterStatusInterval = setInterval(getSubchapterSplittingStatus, 1000);
        } else {
            showMessage('subchapterStatus', `Fehler beim Starten der Aufteilung: ${data.message}`, 'error');
        }
    } catch (error) {
        showMessage('subchapterStatus', `Netzwerkfehler beim Starten der Aufteilung: ${error}`, 'error');
    }
}

async function getSubchapterSplittingStatus() {
    if (!currentSubchapterJobId) return;

    try {
        const response = await fetch(`/api/get_subchapter_status/${currentSubchapterJobId}`);
        const data = await response.json();

        if (response.ok && data.status) {
            showMessage('subchapterStatus', data.message, data.status_type);
            updateProgressBar('subchapterProgressBar', data.progress, 'subchapterCurrentItemInfo', data.current_item, data.current || 0, data.total_items || 0);
            
            if (data.status === 'complete' || data.status === 'error' || data.status === 'warning') {
                clearInterval(subchapterStatusInterval);
                subchapterStatusInterval = null;
                currentSubchapterJobId = null;
                if (data.status === 'complete') {
                     showMessage('subchapterStatus', `Aufteilung abgeschlossen. Output: ${data.output_path || 'N/A'}`, 'success');
                     document.getElementById('sentenceChunkingInputFolder').value = data.output_path; // Nächsten Input aktualisieren
                }
            }
        } else {
            showMessage('subchapterStatus', `Fehler beim Abrufen des Status: ${data.message}`, 'error');
            clearInterval(subchapterStatusInterval);
            subchapterStatusInterval = null;
            currentSubchapterJobId = null;
        }
    } catch (error) {
        showMessage('subchapterStatus', `Netzwerkfehler beim Status-Update: ${error}`, 'error');
        clearInterval(subchapterStatusInterval);
        subchapterStatusInterval = null;
        currentSubchapterJobId = null;
    }
}

// ======================================
// Satz-Chunking
// ======================================
async function scanSentenceChunkingInputFolder() {
    const inputFolder = document.getElementById('sentenceChunkingInputFolder').value;
    showMessage('sentenceChunkingStatus', 'Scanne Ordner nach Texten für Satz-Chunking...', 'info');
    const fileListContainer = document.getElementById('sentenceChunkingInputFileListContainer');
    fileListContainer.style.display = 'block';
    fileListContainer.innerHTML = 'Lade Dateien...';

    try {
        const response = await fetch('/api/scan', { // Wiederverwendung der /api/scan Route
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ directory: inputFolder })
        });
        const data = await response.json();

        if (response.ok) {
            fileListContainer.innerHTML = '<strong>Gefundene TXT Dateien:</strong><br>';
            if (data.files.length > 0) {
                data.files.forEach(file => {
                    fileListContainer.innerHTML += `<div class="file-item">${file.name} (${file.size})</div>`;
                });
                showMessage('sentenceChunkingStatus', `Ordner erfolgreich gescannt. ${data.files.length} Dateien gefunden.`, 'success');
            } else {
                fileListContainer.innerHTML += `<div>Keine .txt Dateien im Ordner gefunden.</div>`;
                showMessage('sentenceChunkingStatus', `Keine .txt Dateien im Ordner gefunden.`, 'warning');
            }
        } else {
            showMessage('sentenceChunkingStatus', `Fehler beim Scannen: ${data.error}`, 'error');
            fileListContainer.innerHTML = `Fehler: ${data.error}`;
        }
    } catch (error) {
        showMessage('sentenceChunkingStatus', `Netzwerkfehler beim Scannen: ${error}`, 'error');
        fileListContainer.innerHTML = `Netzwerkfehler: ${error}`;
    }
}

async function startSentenceChunking() {
    const inputFolder = document.getElementById('sentenceChunkingInputFolder').value;
    const outputFolder = document.getElementById('sentenceChunkingOutputFolder').value;
    const sentencesPerChunk = parseInt(document.getElementById('sentencesPerChunk').value);

    showMessage('sentenceChunkingStatus', 'Satz-Chunking wird gestartet...', 'info');
    updateProgressBar('sentenceChunkingProgressBar', 0, 'sentenceChunkingCurrentItemInfo', '', 0, 0);

    try {
        const response = await fetch('/api/start_sentence_chunking', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                input_folder: inputFolder,
                output_folder: outputFolder,
                sentences_per_chunk: sentencesPerChunk
            })
        });
        const data = await response.json();

        if (response.ok && data.status === 'success') {
            currentSentenceChunkingJobId = data.job_id;
            showMessage('sentenceChunkingStatus', `Satz-Chunking gestartet. Job-ID: ${currentSentenceChunkingJobId}`, 'info');
            if (sentenceChunkingStatusInterval) clearInterval(sentenceChunkingStatusInterval);
            sentenceChunkingStatusInterval = setInterval(getSentenceChunkingStatus, 1000);
        } else {
            showMessage('sentenceChunkingStatus', `Fehler beim Starten des Chunking: ${data.message}`, 'error');
        }
    } catch (error) {
        showMessage('sentenceChunkingStatus', `Netzwerkfehler beim Starten des Chunking: ${error}`, 'error');
    }
}

async function getSentenceChunkingStatus() {
    if (!currentSentenceChunkingJobId) return;

    try {
        const response = await fetch(`/api/get_sentence_chunking_status/${currentSentenceChunkingJobId}`);
        const data = await response.json();

        if (response.ok && data.status) {
            showMessage('sentenceChunkingStatus', data.message, data.status_type);
            updateProgressBar('sentenceChunkingProgressBar', data.progress, 'sentenceChunkingCurrentItemInfo', data.current_item, data.current || 0, data.total_items || 0);
            
            if (data.status === 'complete' || data.status === 'error' || data.status === 'warning') {
                clearInterval(sentenceChunkingStatusInterval);
                sentenceChunkingStatusInterval = null;
                currentSentenceChunkingJobId = null;
                if (data.status === 'complete') {
                             showMessage('sentenceChunkingStatus', `Satz-Chunking abgeschlossen. Output: ${data.output_path || 'N/A'}`, 'success');
                             document.getElementById('ttsFormatInputFolder').value = data.output_path; // Nächsten Input aktualisieren
                        }
                    }
                } else {
                    showMessage('sentenceChunkingStatus', `Fehler beim Abrufen des Status: ${data.message}`, 'error');
                    clearInterval(sentenceChunkingStatusInterval);
                    sentenceChunkingStatusInterval = null;
                    currentSentenceChunkingJobId = null;
                }
            } catch (error) {
                showMessage('sentenceChunkingStatus', `Netzwerkfehler beim Status-Update: ${error}`, 'error');
                clearInterval(sentenceChunkingStatusInterval);
                sentenceChunkingStatusInterval = null;
                currentSentenceChunkingJobId = null;
            }
        }

        // ======================================
        // TTS Formatierung
        // ======================================
        async function scanTtsFormatInputFolder() {
            const inputFolder = document.getElementById('ttsFormatInputFolder').value;
            showMessage('ttsFormattingStatus', 'Scanne Ordner nach Chunks für TTS-Formatierung...', 'info');
            const fileListContainer = document.getElementById('ttsFormatInputFileListContainer');
            fileListContainer.style.display = 'block';
            fileListContainer.innerHTML = 'Lade Dateien...';

            try {
                const response = await fetch('/api/scan', { // Wiederverwendung der /api/scan Route
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ directory: inputFolder })
                });
                const data = await response.json();

                if (response.ok) {
                    fileListContainer.innerHTML = '<strong>Gefundene TXT Chunks:</strong><br>';
                    if (data.files.length > 0) {
                        data.files.forEach(file => {
                            fileListContainer.innerHTML += `<div class="file-item">${file.name} (${file.size})</div>`;
                        });
                        showMessage('ttsFormattingStatus', `Ordner erfolgreich gescannt. ${data.files.length} Chunks gefunden.`, 'success');
                    } else {
                        fileListContainer.innerHTML += `<div>Keine .txt Dateien im Ordner gefunden.</div>`;
                        showMessage('ttsFormattingStatus', `Keine .txt Dateien im Ordner gefunden.`, 'warning');
                    }
                } else {
                    showMessage('ttsFormattingStatus', `Fehler beim Scannen: ${data.error}`, 'error');
                    fileListContainer.innerHTML = `Fehler: ${data.error}`;
                }
            } catch (error) {
                showMessage('ttsFormattingStatus', `Netzwerkfehler beim Scannen: ${error}`, 'error');
                fileListContainer.innerHTML = `Netzwerkfehler: ${error}`;
            }
        }

        async function startTtsFormatting() {
            const inputFolder = document.getElementById('ttsFormatInputFolder').value;
            const outputFolder = document.getElementById('ttsFormatOutputFolder').value;

            showMessage('ttsFormattingStatus', 'TTS-Formatierung wird gestartet...', 'info');
            updateProgressBar('ttsFormattingProgressBar', 0, 'ttsFormattingCurrentItemInfo', '', 0, 0);

            try {
                const response = await fetch('/api/start_tts_formatting', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        input_folder: inputFolder,
                        output_folder: outputFolder
                    })
                });
                const data = await response.json();

                if (response.ok && data.status === 'success') {
                    currentTtsFormattingJobId = data.job_id;
                    showMessage('ttsFormattingStatus', `TTS-Formatierung gestartet. Job-ID: ${currentTtsFormattingJobId}`, 'info');
                    if (ttsFormattingStatusInterval) clearInterval(ttsFormattingStatusInterval);
                    ttsFormattingStatusInterval = setInterval(getTtsFormattingStatus, 1000);
                } else {
                    showMessage('ttsFormattingStatus', `Fehler beim Starten der Formatierung: ${data.message}`, 'error');
                }
            } catch (error) {
                showMessage('ttsFormattingStatus', `Netzwerkfehler beim Starten der Formatierung: ${error}`, 'error');
            }
        }

        async function getTtsFormattingStatus() {
            if (!currentTtsFormattingJobId) return;

            try {
                const response = await fetch(`/api/get_tts_formatting_status/${currentTtsFormattingJobId}`);
                const data = await response.json();

                if (response.ok && data.status) {
                    showMessage('ttsFormattingStatus', data.message, data.status_type);
                    updateProgressBar('ttsFormattingProgressBar', data.progress, 'ttsFormattingCurrentItemInfo', data.current_item, data.current || 0, data.total_items || 0);
                    
                    if (data.status === 'complete' || data.status === 'error' || data.status === 'warning') {
                        clearInterval(ttsFormattingStatusInterval);
                        ttsFormattingStatusInterval = null;
                        currentTtsFormattingJobId = null;
                        if (data.status === 'complete') {
                             showMessage('ttsFormattingStatus', `Formatierung abgeschlossen. Output: ${data.output_path || 'N/A'}`, 'success');
                             document.getElementById('inputFolder').value = data.output_path; // Audio-Input aktualisieren
                             scanAudioInputFolder(); // Audio-Chunks für Generierung scannen
                        }
                    }
                } else {
                    showMessage('ttsFormattingStatus', `Fehler beim Abrufen des Status: ${data.message}`, 'error');
                    clearInterval(ttsFormattingStatusInterval);
                    ttsFormattingStatusInterval = null;
                    currentTtsFormattingJobId = null;
                }
            } catch (error) {
                showMessage('ttsFormattingStatus', `Netzwerkfehler beim Status-Update: ${error}`, 'error');
                clearInterval(ttsFormattingStatusInterval);
                ttsFormattingStatusInterval = null;
                currentTtsFormattingJobId = null;
            }
        }

        // ======================================
        // Text Segment Editor
        // ======================================
        async function listSegments() {
            const segmentsFolder = document.getElementById('segmentsFolder').value;
            const segmentListContainer = document.getElementById('segmentListContainer');
            segmentListContainer.innerHTML = 'Lade Segmente...';
            document.getElementById('segmentEditorMessage').innerHTML = '';

            try {
                const response = await fetch('/api/list_text_segments', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ directory: segmentsFolder })
                });
                const data = await response.json();

                if (response.ok) {
                    segmentListContainer.innerHTML = '';
                    if (data.files.length > 0) {
                        data.files.forEach(file => {
                            segmentListContainer.innerHTML += `<div class="file-item" onclick="loadSegmentContent('${file.path}', this)">${file.name} (${file.size})</div>`;
                        });
                    } else {
                        segmentListContainer.innerHTML += `<div>Keine Textsegmente im Ordner gefunden.</div>`;
                    }
                } else {
                    showMessage('segmentEditorMessage', `Fehler beim Laden der Segmente: ${data.error}`, 'error');
                }
            } catch (error) {
                showMessage('segmentEditorMessage', `Netzwerkfehler beim Laden der Segmente: ${error}`, 'error');
            }
        }

        async function loadSegmentContent(filePath, element) {
            selectedSegmentFilePath = filePath;
            if (selectedSegmentElement) {
                selectedSegmentElement.classList.remove('selected');
            }
            selectedSegmentElement = element;
            selectedSegmentElement.classList.add('selected');

            document.getElementById('segmentEditorMessage').innerHTML = '';
            
            try {
                const response = await fetch('/api/get_text_segment_content', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ file_path: filePath })
                });
                const data = await response.json();

                if (response.ok) {
                    document.getElementById('segmentContent').value = data.content;
                    const fileName = filePath.split('/').pop();
                    showMessage('segmentEditorMessage', `Segment '${fileName}' geladen.`, 'info'); 
                } else {
                    showMessage('segmentEditorMessage', `Fehler beim Laden des Inhalts: ${data.error}`, 'error');
                }
            } catch (error) {
                showMessage('segmentEditorMessage', `Netzwerkfehler beim Laden des Inhalts: ${error}`, 'error');
            }
        }

        async function saveSegmentContent() {
            if (!selectedSegmentFilePath) {
                showMessage('segmentEditorMessage', 'Bitte zuerst ein Segment zum Bearbeiten auswählen.', 'warning');
                return;
            }

            const content = document.getElementById('segmentContent').value;
            showMessage('segmentEditorMessage', 'Speichere Änderungen...', 'info');

            try {
                const response = await fetch('/api/save_text_segment_content', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ file_path: selectedSegmentFilePath, content: content })
                });
                const data = await response.json();

                if (response.ok && data.status === 'success') {
                    showMessage('segmentEditorMessage', data.message, 'success');
                } else {
                    showMessage('segmentEditorMessage', `Fehler beim Speichern: ${data.message || data.error}`, 'error');
                }
            } catch (error) {
                showMessage('segmentEditorMessage', `Netzwerkfehler beim Speichern: ${error}`, 'error');
            }
        }

        // ======================================
        // Hörbuch Generierung
        // ======================================
        async function scanAudioInputFolder() {
            const inputFolder = document.getElementById('inputFolder').value;
            showMessage('generationStatus', 'Scanne Ordner nach TTS-Ready Chunks...', 'info');
            const fileListContainer = document.getElementById('audioChunkFileListContainer');
            fileListContainer.innerHTML = 'Lade Dateien...';

            try {
                const response = await fetch('/api/scan', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ directory: inputFolder })
                });
                const data = await response.json();

                if (response.ok) {
                    fileListContainer.innerHTML = '<strong>Verfügbare TTS-Chunks:</strong><br>';
                    availableAudioChunks = []; // Liste zurücksetzen
                    if (data.files.length > 0) {
                        data.files.forEach(file => {
                            // Speichern Sie den vollständigen Pfad
                            availableAudioChunks.push(file.path); 
                            fileListContainer.innerHTML += `<div class="file-item" data-filepath="${file.path}" onclick="toggleAudioChunkSelection(this)">${file.name} (${file.size})</div>`;
                        });
                        showMessage('generationStatus', `Ordner erfolgreich gescannt. ${data.files.length} Chunks gefunden.`, 'success');
                    } else {
                        fileListContainer.innerHTML += `<div>Keine .txt Dateien im Ordner gefunden.</div>`;
                        showMessage('generationStatus', `Keine .txt Dateien im Ordner gefunden.`, 'warning');
                    }
                } else {
                    showMessage('generationStatus', `Fehler beim Scannen: ${data.error}`, 'error');
                    fileListContainer.innerHTML = `Fehler: ${data.error}`;
                }
            } catch (error) {
                showMessage('generationStatus', `Netzwerkfehler beim Scannen: ${error}`, 'error');
                fileListContainer.innerHTML = `Netzwerkfehler: ${error}`;
            }
        }

        function toggleAudioChunkSelection(element) {
            element.classList.toggle('selected');
        }

        function selectAllAudioChunks() {
            const items = document.querySelectorAll('#audioChunkFileListContainer .file-item');
            items.forEach(item => item.classList.add('selected'));
        }

        function deselectAllAudioChunks() {
            const items = document.querySelectorAll('#audioChunkFileListContainer .file-item');
            items.forEach(item => item.classList.remove('selected'));
        }

        async function startGeneration() {
            const inputFolder = document.getElementById('inputFolder').value;
            const outputDir = document.getElementById('outputDir').value;
            const refAudio = document.getElementById('refAudio').value;
            const refText = document.getElementById('refText').value;
            const language = document.getElementById('language').value;
            const batchSize = parseInt(document.getElementById('batchSize').value);
            const maxWorkers = parseInt(document.getElementById('maxWorkers').value);

            const selectedChunkElements = document.querySelectorAll('#audioChunkFileListContainer .file-item.selected');
            const specificChunkPaths = Array.from(selectedChunkElements).map(el => el.dataset.filepath);

            if (specificChunkPaths.length === 0) {
                showMessage('generationStatus', 'Bitte wählen Sie mindestens einen Audio-Chunk aus der Liste aus.', 'warning');
                return;
            }

            showMessage('generationStatus', 'Generierung wird gestartet...', 'info');
            updateProgressBar('progressBar', 0, 'currentChunkInfo', '', 0, 0);

            try {
                const response = await fetch('/api/start_generation', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        input_folder: inputFolder,
                        output_dir: outputDir,
                        ref_audio: refAudio,
                        ref_text: refText,
                        language: language,
                        batch_size: batchSize,
                        max_workers: maxWorkers,
                        specific_chunk_paths: specificChunkPaths // Hier die ausgewählten Pfade senden
                    })
                });
                const data = await response.json();

                if (response.ok && data.status === 'success') {
                    currentAudioJobId = data.job_id;
                    showMessage('generationStatus', `Generierung gestartet. Job-ID: ${currentAudioJobId}`, 'info');
                    if (audioStatusInterval) clearInterval(audioStatusInterval);
                    audioStatusInterval = setInterval(getGenerationStatus, 1000);
                } else {
                    showMessage('generationStatus', `Fehler beim Starten der Generierung: ${data.message}`, 'error');
                }
            } catch (error) {
                showMessage('generationStatus', `Netzwerkfehler beim Starten der Generierung: ${error}`, 'error');
            }
        }

        async function getGenerationStatus() {
            if (!currentAudioJobId) return;

            try {
                const response = await fetch(`/api/get_generation_status/${currentAudioJobId}`);
                const data = await response.json();

                if (response.ok && data.status) {
                    showMessage('generationStatus', data.message, data.status_type);
                    updateProgressBar('progressBar', data.progress, 'currentChunkInfo', data.current_chunk, data.current || 0, data.total_chunks || 0);

                    if (data.status === 'complete' || data.status === 'error' || data.status === 'warning') {
                        clearInterval(audioStatusInterval);
                        audioStatusInterval = null;
                        currentAudioJobId = null;
                        if (data.status === 'complete') {
                            showMessage('generationStatus', `Generierung abgeschlossen. Output: ${data.output_path || 'N/A'}`, 'success');
                        }
                    }
                } else {
                    showMessage('generationStatus', `Fehler beim Abrufen des Status: ${data.message}`, 'error');
                    clearInterval(audioStatusInterval);
                    audioStatusInterval = null;
                    currentAudioJobId = null;
                }
            } catch (error) {
                showMessage('generationStatus', `Netzwerkfehler beim Status-Update: ${error}`, 'error');
                clearInterval(audioStatusInterval);
                audioStatusInterval = null;
                currentAudioJobId = null;
            }
        }

        // ======================================
        // Clear Status Funktionen für alle Sektionen
        // ======================================
        function clearAudioStatus() {
            clearInterval(audioStatusInterval); audioStatusInterval = null; currentAudioJobId = null;
            document.getElementById('generationStatus').innerText = 'Bereit.';
            document.getElementById('progressBar').style.width = '0%'; document.getElementById('progressBar').innerText = '0%';
            document.getElementById('currentChunkInfo').innerText = '';
            document.getElementById('audioErrorMessage').innerText = '';
            document.getElementById('audioChunkFileListContainer').innerHTML = 'Bitte Ordner scannen, um Chunks anzuzeigen.';
        }
        function clearManuscriptStatus() {
            clearInterval(manuscriptStatusInterval); manuscriptStatusInterval = null; currentManuscriptJobId = null;
            document.getElementById('manuscriptStatus').innerText = 'Bereit.';
            document.getElementById('manuscriptProgressBar').style.width = '0%'; document.getElementById('manuscriptProgressBar').innerText = '0%';
            document.getElementById('manuscriptCurrentItemInfo').innerText = '';
            document.getElementById('manuscriptErrorMessage').innerText = '';
            document.getElementById('manuscriptFileListContainer').style.display = 'none';
            document.getElementById('manuscriptOutputFile').value = '';
        }
        function clearSubchapterStatus() {
            clearInterval(subchapterStatusInterval); subchapterStatusInterval = null; currentSubchapterJobId = null;
            document.getElementById('subchapterStatus').innerText = 'Bereit.';
            document.getElementById('subchapterProgressBar').style.width = '0%'; document.getElementById('subchapterProgressBar').innerText = '0%';
            document.getElementById('subchapterCurrentItemInfo').innerText = '';
            document.getElementById('subchapterErrorMessage').innerText = '';
            document.getElementById('subchapterInputFileListContainer').style.display = 'none';
        }
        function clearSentenceChunkingStatus() {
            clearInterval(sentenceChunkingStatusInterval); sentenceChunkingStatusInterval = null; currentSentenceChunkingJobId = null;
            document.getElementById('sentenceChunkingStatus').innerText = 'Bereit.';
            document.getElementById('sentenceChunkingProgressBar').style.width = '0%'; document.getElementById('sentenceChunkingProgressBar').innerText = '0%';
            document.getElementById('sentenceChunkingCurrentItemInfo').innerText = '';
            document.getElementById('sentenceChunkingErrorMessage').innerText = '';
            document.getElementById('sentenceChunkingInputFileListContainer').style.display = 'none';
        }
        function clearTtsFormattingStatus() {
            clearInterval(ttsFormattingStatusInterval); ttsFormattingStatusInterval = null; currentTtsFormattingJobId = null;
            document.getElementById('ttsFormattingStatus').innerText = 'Bereit.';
            document.getElementById('ttsFormattingProgressBar').style.width = '0%'; document.getElementById('ttsFormattingProgressBar').innerText = '0%';
            document.getElementById('ttsFormattingCurrentItemInfo').innerText = '';
            document.getElementById('ttsFormattingErrorMessage').innerText = '';
            document.getElementById('ttsFormatInputFileListContainer').style.display = 'none';
        }


        // Exponiere Funktionen global, damit onclick-Attribute sie finden können
        window.scanManuscriptFolder = scanManuscriptFolder;
        window.selectManuscriptFile = selectManuscriptFile;
        window.startManuscriptProcessing = startManuscriptProcessing;
        window.getManuscriptProcessingStatus = getManuscriptProcessingStatus; 
        window.clearManuscriptStatus = clearManuscriptStatus;

        window.scanSubchapterInputFolder = scanSubchapterInputFolder;
        window.startSubchapterSplitting = startSubchapterSplitting;
        window.getSubchapterSplittingStatus = getSubchapterSplittingStatus;
        window.clearSubchapterStatus = clearSubchapterStatus;

        window.scanSentenceChunkingInputFolder = scanSentenceChunkingInputFolder;
        window.startSentenceChunking = startSentenceChunking;
        window.getSentenceChunkingStatus = getSentenceChunkingStatus;
        window.clearSentenceChunkingStatus = clearSentenceChunkingStatus;

        window.scanTtsFormatInputFolder = scanTtsFormatInputFolder;
        window.startTtsFormatting = startTtsFormatting;
        window.getTtsFormattingStatus = getTtsFormattingStatus;
        window.clearTtsFormattingStatus = clearTtsFormattingStatus;

        window.listSegments = listSegments;
        window.loadSegmentContent = loadSegmentContent;
        window.saveSegmentContent = saveSegmentContent;

        window.scanAudioInputFolder = scanAudioInputFolder;
        window.toggleAudioChunkSelection = toggleAudioChunkSelection;
        window.selectAllAudioChunks = selectAllAudioChunks;
        window.deselectAllAudioChunks = deselectAllAudioChunks;
        window.startGeneration = startGeneration;
        window.getGenerationStatus = getGenerationStatus;
        window.clearAudioStatus = clearAudioStatus;

        // Initialisierung beim Laden der Seite
        document.addEventListener('DOMContentLoaded', () => {
            listSegments(); // Lade Segmente im Editor beim Start
            scanAudioInputFolder(); // Lade Audio-Chunks beim Start
        });'''
    
    js_file_path = os.path.join(app.static_folder, 'js', 'script.js')
    with open(js_file_path, 'w', encoding='utf-8') as f:
        f.write(js_content)
    app_logger.info(f"✅ JavaScript-Datei 'script.js' im Ordner 'static/js/' erstellt/aktualisiert.")
    
    app.run(host='0.0.0.0', port=5000, debug=True)