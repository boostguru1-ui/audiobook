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

# =========================
# KONFIGURATION
# =========================
# BASE_PATH sollte das Stammverzeichnis des Projekts sein
# Wenn dieses Skript in 'scripts/' liegt, gehen wir eine Ebene hoch.
BASE_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))

# Standard-Pfade (können über Argumente überschrieben werden)
DEFAULT_INPUT_FOLDER = os.path.join(BASE_PATH, "tts_ready_chunks")
DEFAULT_OUTPUT_DIR = os.path.join(BASE_PATH, "audio_chunks")
DEFAULT_REF_AUDIO = os.path.join(BASE_PATH, "misc", "ref_audio.wav")
DEFAULT_REF_TEXT = "Einleitung. Besondere Zeiten erfordern besondere Maßnahmen. Der Grundstein für dieses Buch wurde während der Pandemie gelegt, einer besonderen Zeit für mich."
DEFAULT_LANGUAGE = "German"
DEFAULT_BATCH_SIZE = 16 # Neue Standard-Batch-Größe für parallele Generierung
DEFAULT_MAX_WORKERS = 6 # Anzahl der Worker für ThreadPoolExecutor (typisch 1-4 für TTS)

# Logging-Setup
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
def generate_audio_for_chunk(model, chunk_data, ref_audio_path, ref_text, language, output_dir_full_path):
    block_id, final_text = chunk_data
    output_path = os.path.join(output_dir_full_path, f"{block_id}.wav")

    if os.path.exists(output_path) and os.path.getsize(output_path) > 5000:
        logging.info(f"⏭️ {block_id}.wav existiert bereits. Überspringe.")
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

        # Normalisieren
        max_vol = np.max(np.abs(audio_array))
        if max_vol > 0:
            audio_array = audio_array / max_vol * 0.9

        # 1.5 Sekunden Pause
        silence = np.zeros(int(sample_rate * 1.5), dtype=np.float32)
        audio_with_pause = np.concatenate([audio_array, silence])

        sf.write(
            output_path,
            audio_with_pause,
            sample_rate,
            format='WAV',
            subtype='PCM_16'
        )
        logging.info(f"✅ {block_id}.wav erzeugt.")
        return block_id, "success"

    except Exception as e:
        logging.error(f"❌ Fehler bei {block_id}: {e}")
        return block_id, f"error: {e}"


# =========================
# HAUPTFUNKTION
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
    args = parser.parse_args()

    # =========================
    # PFAD-AUFLÖSUNG
    # =========================
    # Ermitteln Sie das Skriptverzeichnis
    script_dir = os.path.dirname(os.path.abspath(__file__))
    # Wenn BASE_PATH im aktuellen Skript immer der übergeordnete Ordner ist (../), dann ist das der Projekt-Root
    project_root = os.path.abspath(os.path.join(script_dir, '..'))

    # Funktion zur robusten Pfadauflösung
    def resolve_path(arg_path, default_base=project_root):
        if os.path.isabs(arg_path):
            return arg_path
        else:
            # Kombiniert den Standard-Basispfad mit dem Argumentpfad.
            # os.path.join ist intelligent genug, um .../dir1/../dir2 korrekt zu behandeln.
            return os.path.abspath(os.path.join(default_base, arg_path))

    input_folder_full_path = resolve_path(args.input_folder, default_base=project_root)
    output_dir_full_path = resolve_path(args.output_dir, default_base=project_root)
    ref_audio_full_path = resolve_path(args.ref_audio, default_base=project_root)

    os.makedirs(output_dir_full_path, exist_ok=True)
    os.makedirs(os.path.join(project_root, "logs"), exist_ok=True) # Stelle sicher, dass der logs-Ordner existiert

    logging.info("🚀 Lade Qwen TTS Modell...")
    try:
        model = Qwen3TTSModel.from_pretrained(
            "Qwen/Qwen3-TTS-12Hz-1.7B-Base",
            dtype=torch.bfloat16,
            device_map="cuda"
        )
        logging.info("✅ Modell geladen.")
    except Exception as e:
        logging.error(f"❌ Fehler beim Laden des Qwen TTS Modells: {e}")
        logging.error("Bitte stellen Sie sicher, dass die qwen_tts Bibliothek installiert ist, eine CUDA-kompatible GPU verfügbar ist und die notwendigen Abhängigkeiten erfüllt sind.")
        return

    # =========================
    # TXT-DATEIEN EINLESEN
    # =========================
    txt_files = sorted(Path(input_folder_full_path).glob("*.txt"))
    
    if not txt_files:
        logging.warning(f"Keine Textdateien im Input-Ordner gefunden: {input_folder_full_path}")
        return

    logging.info(f"📄 Gefundene Textdateien: {len(txt_files)} im Ordner {input_folder_full_path}")

    # Vorbereitung der Chunks für die Verarbeitung
    chunks_to_process = []
    for txt_path in txt_files:
        try:
            with open(txt_path, "r", encoding="utf-8") as f:
                raw_text = f.read()
            final_text = clean_text(raw_text)
            block_id = txt_path.stem
            chunks_to_process.append((block_id, final_text))
        except Exception as e:
            logging.error(f"❌ Fehler beim Lesen oder Bereinigen von {txt_path.name}: {e}")

    # =========================
    # PARALLELES RENDERING
    # =========================
    logging.info(f"Parallel rendering mit {args.max_workers} Workern und Batch-Größe {args.batch_size}...")

    results = []
    with ThreadPoolExecutor(max_workers=args.max_workers) as executor:
        future_to_chunk = {
            executor.submit(generate_audio_for_chunk, model, chunk, ref_audio_full_path, args.ref_text, args.language, output_dir_full_path):
            chunk[0] for chunk in chunks_to_process
        }

        for i, future in enumerate(as_completed(future_to_chunk), 1):
            chunk_id = future_to_chunk[future]
            try:
                block_id, status = future.result()
                results.append({"block_id": block_id, "status": status})
                logging.info(f"Fortschritt: {i}/{len(chunks_to_process)} Chunks verarbeitet. {block_id}: {status}")
            except Exception as exc:
                logging.error(f'{chunk_id} erzeugte eine Ausnahme: {exc}')
                results.append({"block_id": chunk_id, "status": f"error: {exc}"})

            if i % 10 == 0:
                torch.cuda.empty_cache()
    
    # Optional: Ergebnisse in einer JSON-Datei speichern
    results_json_path = os.path.join(output_dir_full_path, "rendering_results.json")
    with open(results_json_path, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=4)
    logging.info(f"Rendering-Ergebnisse gespeichert in: {results_json_path}")

    logging.info("\n🏁 FERTIG.")
    logging.info(f"📂 Dateien gespeichert in: {output_dir_full_path}")


if __name__ == "__main__":
    main()
