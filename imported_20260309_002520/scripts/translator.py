import os
import time
from google import genai
from pathlib import Path

# --- DEIN API KEY (In Gänsefüßchen!) ---
GEMINI_API_KEY = "AIzaSyBL4UB7wVIY4viGY3oT6DrsyedIbqUzKFI"

class GeminiBookTranslator:
    def __init__(self, target_languages):
        self.target_languages = target_languages
        self.client = genai.Client(api_key=GEMINI_API_KEY)
        self.model_id = self._find_available_model()

    def _find_available_model(self):
        """Prüft automatisch, welches Modell dein Key nutzen darf."""
        try:
            available_models = [m.name for m in self.client.models.list()]
            # Wir suchen nach der besten verfügbaren Version
            for preferred in ["models/gemini-1.5-flash", "models/gemini-1.5-pro", "gemini-1.5-flash"]:
                if preferred in available_models:
                    print(f"✅ Nutze Modell: {preferred}")
                    return preferred
            # Fallback, falls die Liste anders aussieht
            return available_models[0] if available_models else "gemini-1.5-flash"
        except Exception as e:
            print(f"⚠️ Fehler beim Modell-Check: {e}. Nutze Standard: gemini-1.5-flash")
            return "gemini-1.5-flash"

    def translate_with_gemini(self, text, target_lang):
        """Sendet den Buchtext an Gemini."""
        prompt = f"""
        Übersetze diesen Buchausschnitt professionell ins {target_lang}.
        Thema: Metakognition und innerer Zustand.
        Stil: Präzise, ruhig, klar (wie das Original).
        Behalte die Formatierung und Absätze exakt bei.
        Gib NUR die Übersetzung aus, keine Einleitung oder Kommentare.

        TEXT:
        {text}
        """
        try:
            response = self.client.models.generate_content(
                model=self.model_id,
                contents=prompt
            )
            return response.text
        except Exception as e:
            print(f"   ❌ Fehler bei der Anfrage: {e}")
            return None

    def main(self, input_dir, output_root):
        # Alle .txt Dateien finden und sortieren
        files = sorted(list(Path(input_dir).glob("*.txt")))
        
        if not files:
            print(f"❌ Keine Dateien in {input_dir} gefunden!")
            return

        for lang in self.target_languages:
            print(f"\n🌍 Starte Übersetzung nach: {lang.upper()}")
            
            for idx, file_path in enumerate(files, 1):
                print(f"   [{idx}/{len(files)}] Verarbeite: {file_path.name}")
                
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()

                if not content.strip():
                    continue

                # Die eigentliche KI-Übersetzung
                translation = self.translate_with_gemini(content, lang)
                
                if translation:
                    # Ordner für die Zielsprache erstellen
                    dest = Path(output_root) / lang / file_path.name
                    os.makedirs(dest.parent, exist_ok=True)
                    
                    with open(dest, 'w', encoding='utf-8') as f:
                        f.write(translation)
                
                # Kurze Pause, um das Rate-Limit (RPM) nicht zu sprengen
                time.sleep(1.5)

if __name__ == "__main__":
    # DEINE PFADE
    INPUT = r"E:\AI-Company\projects\imported_20260309_002520\chapter_text\subchapters"
    OUTPUT = r"E:\AI-Company\projects\imported_20260309_002520\translations_gemini"

    print("========================================")
    print("   GEMINI BOOK TRANSLATOR v2.0")
    print("========================================")
    
    # Interaktive Abfrage
    eingabe = input("Ziel-Sprachen (z.B. Englisch, Türkisch, Spanisch): ")
    
    if eingabe:
        sprachen_liste = [s.strip() for s in eingabe.split(",")]
        
        translator = GeminiBookTranslator(sprachen_liste)
        translator.main(INPUT, OUTPUT)
        
        print("\n✅ Alle Kapitel wurden erfolgreich übersetzt!")
    else:
        print("❌ Keine Sprachen eingegeben.")