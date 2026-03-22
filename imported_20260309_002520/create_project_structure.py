import os

# Projektordner
BASE_DIR = "audiobook_pipeline"

# Ordnerstruktur
folders = [
    "manuskript_input",
    "translated_text",
    "chunks_text",
    "chunks_clean",
    "audio_chunks",
    "rerender_queue",
    "chapters_audio",
    "final_audiobook",
    "logs",
    "scripts"
]

def create_structure():
    print("Erzeuge Projektstruktur...\n")

    # Hauptordner erstellen
    os.makedirs(BASE_DIR, exist_ok=True)

    for folder in folders:
        path = os.path.join(BASE_DIR, folder)
        os.makedirs(path, exist_ok=True)
        print(f"✔ Ordner erstellt: {path}")

    print("\nProjektstruktur fertig.")

if __name__ == "__main__":
    create_structure()