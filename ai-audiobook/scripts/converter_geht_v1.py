import os
import json
import time
import requests
from docx import Document
from concurrent.futures import ThreadPoolExecutor

# --- KONFIGURATION (JETZT MIT 2.5 POWER) ---
API_KEY = "AIzaSyBYhAyQ1s8l7K9qH99Nv3hU6vq0CQmprxk"
INPUT_FILE = "./input_raw/errfolg_kapitel_struktur.docx"
OUTPUT_FILE = "audiobook_data.json"

# Der exakte Name aus deiner curl-Abfrage
MODEL = "gemini-2.5-flash"
# Wir nutzen v1, da das laut curl die Basis für diese Stable-Modelle ist
API_URL = f"https://generativelanguage.googleapis.com/v1/models/{MODEL}:generateContent?key={API_KEY}"

MAX_WORKERS = 5 

def call_gemini(block_tuple):
    text_block, block_id, current_title = block_tuple
    headers = {"Content-Type": "application/json"}
    
    prompt = (
        f"Kontext-Titel: '{current_title}'.\n"
        "Verarbeite diesen Textblock für ein Hörbuch-JSON.\n\n"
        "STRIKTE REGELN:\n"
        "1. IDENTIFIKATION: Prüfe, ob der Text mit [Kapitel], [Sub] oder [Head] beginnt.\n"
        "2. TITEL-EXTRAKTION: Wenn ja, extrahiere den Text DANACH. Entferne die Klammern [] und Wörter wie 'Kapitel', 'Sub' oder 'Head'.\n"
        "   Dieser bereinigte Text ist dein neuer 'title'. Das Feld 'content' bleibt dann LEER (\"\").\n"
        "3. TEXT-BLOCK: Wenn der Text KEINE dieser Klammern hat, ist es normaler Inhalt.\n"
        "   Nutze hier den 'Kontext-Titel' (ebenfalls ohne [] Tags) als 'title' und den Text als 'content'.\n"
        "4. KEIN METAL-DATA: Nimm NIEMALS die Wörter [Kapitel], [Sub], [Head] oder die Klammern [] in das JSON auf.\n\n"
        f"Text zum Verarbeiten: {text_block}\n\n"
        "Antworte NUR mit validem JSON: {\"title\": \"...\", \"content\": \"...\"}"
    )
    
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": 0.1 # Niedrige Temp für präzises JSON
        }
    }

    try:
        response = requests.post(API_URL, headers=headers, json=payload, timeout=30)
        if response.status_code == 200:
            res_json = response.json()
            raw_text = res_json['candidates'][0]['content']['parts'][0]['text']
            clean_json = raw_text.strip().replace("```json", "").replace("```", "")
            data = json.loads(clean_json)
            data["block_id"] = block_id
            return data
        else:
            print(f"\n[!] Fehler Block {block_id}: Status {response.status_code} - {response.text}")
    except Exception as e:
        print(f"\n[!] Exception Block {block_id}: {e}")
    return None

def main():
    if not os.path.exists(INPUT_FILE):
        print(f"Datei {INPUT_FILE} nicht gefunden!")
        return

    doc = Document(INPUT_FILE)
    all_paragraphs = [p.text.strip() for p in doc.paragraphs if len(p.text.strip()) > 5]
    total_count = len(all_paragraphs)
    
    processed_results = []
    active_title = "Einleitung" 

    print(f"--- Turbo-Modus: {MODEL} mit {MAX_WORKERS} Workers ---")
    print(f"--- Ziel: {total_count} Blöcke ---")

    for i in range(0, total_count, MAX_WORKERS):
        batch = []
        for j in range(MAX_WORKERS):
            idx = i + j
            if idx < total_count:
                text = all_paragraphs[idx]
                if any(tag in text for tag in ["[KAPITEL]", "Sub", "Head"]):
                    active_title = text
                batch.append((text, idx + 1, active_title))

        with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
            results = list(executor.map(call_gemini, batch))

        for res in results:
            if res:
                processed_results.append(res)

        # Speichern mit Flush-Garantie
        with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
            json.dump(processed_results, f, ensure_ascii=False, indent=4)
            f.flush()
            os.fsync(f.fileno())

        print(f"Fortschritt: {min(i + MAX_WORKERS, total_count)}/{total_count}...", end="\r")
        time.sleep(1.0) # Bei 2.5 Flash können wir sogar etwas schneller takten

    print(f"\n--- ERFOLG! {total_count} Blöcke verarbeitet. ---")

if __name__ == "__main__":
    main()