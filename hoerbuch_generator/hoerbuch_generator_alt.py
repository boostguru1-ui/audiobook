import os
import torch
import numpy as np
import soundfile as sf
from pathlib import Path
from qwen_tts.inference.qwen3_tts_model import Qwen3TTSModel
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import logging
import json
import sys
import time 

# =========================
# KONFIGURATION
# =========================
BASE_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))

DEFAULT_INPUT_FOLDER = os.path.join(BASE_PATH, "tts_ready_chunks")
DEFAULT_OUTPUT_DIR = os.path.join(BASE_PATH, "audio_chunks")
DEFAULT_REF_AUDIO = os.path.join(BASE_PATH, "misc", "ref_audio.wav")
DEFAULT_REF_TEXT = "Einleitung. Besondere Zeiten erfordern besondere Maßnahmen. Der Grundstein für dieses Buch wurde während der Pandemie gelegt, einer besonderen Zeit für mich."
DEFAULT_LANGUAGE = "German"
DEFAULT_BATCH_SIZE = 16 
DEFAULT_MAX_WORKERS = 6 

log_file_path = os.path.join(BASE_PATH, "logs", "hoerbuch_generator.log")
os.makedirs(os.path.dirname(log_file_path), exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file_path),
        logging.StreamHandler(sys.stdout)
    ]
)

# =========================
# TEXT-ANPASSUNG
# =========================
REPLACEMENTS = {
    "Luiz": "Luis",
    "Nail": "Neil",
    "Mindset": "Maind-set",
    "Success": "Sak-sess",
    "Business": "Bis-ness",
    "Efficiency": "Ef-fishen-si",
    "E-Mail": "Ih-Meil",
    ". ": ". ... ",
    "! ": "! ... ",
    "? ": "? ... ",
}

def clean_text(text):
    for original, replacement in REPLACEMENTS.items():
        text = text.replace(original, replacement)
    return text.strip()

# =========================
# AUDIO-GENERIERUNG FUNKTION
# =========================
def generate_audio_for_chunk(model, chunk_data, ref_audio_path, ref_text, language, output_dir_full_path, progress_callback=None, current_chunk_idx=0, total_chunks=0):
    block_id, final_text = chunk_data
    output_path = os.path.join(output_dir_full_path, f"{block_id}.wav")

    if os.path.exists(output_path) and os.path.getsize(output_path) > 5000:
        message = f"⏭️ {block_id}.wav existiert bereits. Überspringe."
        logging.info(message)
        if progress_callback:
            progress_callback(current_chunk_idx, total_chunks, message, "skipped", block_id)
        return block_id, "skipped"

    try:
        result = model.generate_voice_clone(
            text=final_text,
            ref_audio=ref_audio_path,
            ref_text=ref_text,
            language=language
        )
        audio_data, sample_rate = result
        audio_array = np.array(audio_data).flatten().astype(np.float32)

        max_vol = np.max(np.abs(audio_array))
        if max_vol > 0:
            audio_array = audio_array / max_vol * 0.9

        silence = np.zeros(int(sample_rate * 1.5), dtype=np.float32)
        audio_with_pause = np.concatenate([audio_array, silence])

        sf.write(
            output_path,
            audio_with_pause,
            sample_rate,
            format='WAV',
            subtype='PCM_16'
        )
        message = f"✅ {block_id}.wav erzeugt."
        logging.info(message)
        if progress_callback:
            progress_callback(current_chunk_idx, total_chunks, message, "success", block_id)
        return block_id, "success"
    except Exception as e:
        message = f"❌ Fehler bei {block_id}: {e}"
        logging.error(message)
        if progress_callback:
            progress_callback(current_chunk_idx, total_chunks, message, "error", block_id)
        return block_id, f"error: {e}"

# =========================
# HAUPT-GENERIERUNGS-FUNKTION (für API-Aufrufe)
# =========================
def generate_audiobook_api(
    input_folder: str = DEFAULT_INPUT_FOLDER, # Input-Ordner für Chunks
    output_dir: str = DEFAULT_OUTPUT_DIR,
    ref_audio: str = DEFAULT_REF_AUDIO,
    ref_text: str = DEFAULT_REF_TEXT,
    language: str = DEFAULT_LANGUAGE,
    batch_size: int = DEFAULT_BATCH_SIZE,
    max_workers: int = DEFAULT_MAX_WORKERS,
    specific_chunk_paths: list[str] = None, # NEU: Liste spezifischer Dateipfade
    progress_callback=None # Callback-Funktion für Status-Updates
):
    """
    Generiert Hörbuch-Chunks aus Textdateien.
    Diese Funktion ist für die Integration in eine API/GUI vorgesehen.
    """
    
    # Pfad-Auflösung (angepasst für API-Kontext, project_root als BASE_PATH)
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.abspath(os.path.join(script_dir, '..'))

    def resolve_path_api(arg_path, default_base=project_root):
        if os.path.isabs(arg_path):
            return arg_path
        else:
            return os.path.abspath(os.path.join(default_base, arg_path))

    input_folder_full_path = resolve_path_api(input_folder, default_base=project_root)
    output_dir_full_path = resolve_path_api(output_dir, default_base=project_root)
    ref_audio_full_path = resolve_path_api(ref_audio, default_base=project_root)

    os.makedirs(output_dir_full_path, exist_ok=True)
    os.makedirs(os.path.join(project_root, "logs"), exist_ok=True)

    if progress_callback:
        progress_callback(0, 1, "🚀 Lade Qwen TTS Modell...", "info", "model_load")
    logging.info("🚀 Lade Qwen TTS Modell...")
    
    model = None
    try:
        model = Qwen3TTSModel.from_pretrained(
            "Qwen/Qwen3-TTS-12Hz-1.7B-Base",
            dtype=torch.bfloat16,
            device_map="cuda" 
        )
        if progress_callback:
            progress_callback(1, 1, "✅ Modell geladen.", "info", "model_load")
        logging.info("✅ Modell geladen.")
    except Exception as e:
        message = f"❌ Fehler beim Laden des Qwen TTS Modells: {e}. Bitte stellen Sie sicher, dass die qwen_tts Bibliothek installiert ist, eine CUDA-kompatible GPU verfügbar ist und die notwendigen Abhängigkeiten erfüllt sind."
        logging.error(message)
        if progress_callback:
            progress_callback(0, 1, message, "error", "model_load_failed")
        return {"status": "error", "message": message}

    # =========================
    # TXT-DATEIEN EINLESEN (ANGEPASST FÜR specific_chunk_paths)
    # =========================
    chunk_file_paths_actual = []
    if specific_chunk_paths:
        logging.info(f"Verarbeite spezifische Chunks: {len(specific_chunk_paths)}")
        if progress_callback:
            progress_callback(0, 1, f"Verarbeite spezifische Chunks: {len(specific_chunk_paths)}", "info", "specific_chunks")
        # Hier müssen wir die Pfade absichern und prüfen, ob sie existieren
        for p in specific_chunk_paths:
            full_p = resolve_path_api(p, default_base=project_root) # Auch spezifische Pfade auflösen
            if os.path.exists(full_p) and full_p.endswith(".txt"):
                chunk_file_paths_actual.append(Path(full_p))
            else:
                logging.warning(f"WARNUNG: Spezifischer Chunk-Pfad existiert nicht oder ist ungültig: {p}")
    else:
        # Bestehendes Verhalten: Alle .txt-Dateien im Input-Ordner globben
        chunk_file_paths_actual = sorted(Path(input_folder_full_path).glob("*.txt"))

    if not chunk_file_paths_actual:
        message = f"Keine Textdateien im Input-Ordner gefunden: {input_folder_full_path} (oder in 'specific_chunk_paths')."
        logging.warning(message)
        if progress_callback:
            progress_callback(0, 1, message, "warning", "no_files")
        return {"status": "warning", "message": message}

    logging.info(f"📄 Gefundene Textdateien für Generierung: {len(chunk_file_paths_actual)}.")
    if progress_callback:
        progress_callback(0, len(chunk_file_paths_actual), f"📄 {len(chunk_file_paths_actual)} Textdateien gefunden.", "info", "files_found")

    chunks_to_process = []
    for txt_path in chunk_file_paths_actual:
        try:
            with open(txt_path, "r", encoding="utf-8") as f:
                raw_text = f.read()
            final_text = clean_text(raw_text)
            block_id = txt_path.stem
            chunks_to_process.append((block_id, final_text))
        except Exception as e:
            logging.error(f"❌ Fehler beim Lesen oder Bereinigen von {txt_path.name}: {e}")
            chunks_to_process.append((txt_path.stem, "")) 

    # =========================
    # PARALLELES RENDERING
    # =========================
    total_chunks = len(chunks_to_process)
    if not chunks_to_process:
        message = "Keine Chunks zur Verarbeitung übrig nach dem Einlesen."
        logging.warning(message)
        if progress_callback:
            progress_callback(0, 1, message, "warning", "no_chunks_after_processing")
        return {"status": "warning", "message": message}

    logging.info(f"Parallel rendering mit {max_workers} Workern und Batch-Größe {batch_size}...")
    if progress_callback:
        progress_callback(0, total_chunks, f"Startet Generierung von {total_chunks} Chunks...", "info", "generation_start")

    results = []
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        future_to_chunk = {
            executor.submit(
                generate_audio_for_chunk,
                model,
                chunk,
                ref_audio_full_path,
                ref_text,
                language,
                output_dir_full_path,
                progress_callback, 
                idx + 1, 
                total_chunks 
            ): (idx + 1, chunk[0]) for idx, chunk in enumerate(chunks_to_process)
        }
        
        for i, future in enumerate(as_completed(future_to_chunk), 1):
            chunk_idx_for_report, chunk_id_for_report = future_to_chunk[future]
            try:
                block_id, status = future.result()
                results.append({"block_id": block_id, "status": status})
            except Exception as exc:
                message = f'{chunk_id_for_report} erzeugte eine Ausnahme: {exc}'
                logging.error(message)
                results.append({"block_id": chunk_id_for_report, "status": f"error: {exc}"})
                if progress_callback:
                    progress_callback(chunk_idx_for_report, total_chunks, message, "error", chunk_id_for_report)
            
            if i % 10 == 0: 
                torch.cuda.empty_cache()
            
            #time.sleep(0.1) # Kleines Delay für GUI-Updates, nur für Testzwecke, in Produktion entfernen!

    results_json_path = os.path.join(output_dir_full_path, "rendering_results.json")
    with open(results_json_path, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=4)
    logging.info(f"Rendering-Ergebnisse gespeichert in: {results_json_path}")
    
    final_message = f"\n🏁 FERTIG. {len(results)} Chunks verarbeitet."
    logging.info(final_message)
    logging.info(f"📂 Dateien gespeichert in: {output_dir_full_path}")
    
    if progress_callback:
        progress_callback(total_chunks, total_chunks, final_message, "complete", "finished")
        
    return {"status": "success", "message": final_message, "output_path": output_dir_full_path, "results": results}


# =========================
# HAUPTFUNKTION FÜR KOMMANDOZEILEN-AUFRUF (bleibt wie es war)
# =========================
def main():
    parser = argparse.ArgumentParser(description="Generate audio from text chunks using Qwen3-TTS.")
    parser.add_argument("--input_folder", type=str, default=DEFAULT_INPUT_FOLDER,
                        help=f"Path to the input folder containing text chunks (e.g., '{os.path.basename(DEFAULT_INPUT_FOLDER)}').")
    parser.add_argument("--output_dir", type=str, default=DEFAULT_OUTPUT_DIR,
                        help=f"Path to the output directory for generated audio files (e.g., '{os.path.basename(DEFAULT_OUTPUT_DIR)}').")
    parser.add_argument("--ref_audio", type=str, default=DEFAULT_REF_AUDIO,
                        help=f"Path to the reference audio file for voice cloning (e.g., '{os.path.basename(DEFAULT_REF_AUDIO)}').")
    parser.add_argument("--ref_text", type=str, default=DEFAULT_REF_TEXT,
                        help="Text corresponding to the reference audio for voice cloning.")
    parser.add_argument("--language", type=str, default=DEFAULT_LANGUAGE,
                        help=f"Language for TTS generation (e.g., '{DEFAULT_LANGUAGE}').")
    parser.add_argument("--batch_size", type=int, default=DEFAULT_BATCH_SIZE,
                        help=f"Number of chunks to process in a single batch for parallel generation. Default is {DEFAULT_BATCH_SIZE}.")
    parser.add_argument("--max_workers", type=int, default=DEFAULT_MAX_WORKERS,
                        help=f"Number of worker threads for parallel audio generation. Default is {DEFAULT_MAX_WORKERS}. (Consider GPU memory for higher values)")
    # Hier gibt es keine CLI-Option für specific_chunk_paths, da dies für die GUI-Auswahl ist.
    args = parser.parse_args()

    logging.info("Starting hoerbuch_generator from command line.")
    # Ruft die neue API-Funktion auf
    generate_audiobook_api(
        input_folder=args.input_folder,
        output_dir=args.output_dir,
        ref_audio=args.ref_audio,
        ref_text=args.ref_text,
        language=args.language,
        batch_size=args.batch_size,
        max_workers=args.max_workers,
        specific_chunk_paths=None, # Für CLI immer None
        progress_callback=None 
    )


if __name__ == "__main__":
    main()
