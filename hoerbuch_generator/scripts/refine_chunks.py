from google import genai
import os
import time

# API Client
client = genai.Client(api_key=os.getenv("AIzaSyBYhAyQ1s8l7K9qH99Nv3hU6vq0CQmprxk"))

# Ordner
INPUT_FOLDER = "../chunks"
OUTPUT_FOLDER = "../refined"

os.makedirs(OUTPUT_FOLDER, exist_ok=True)


def refine_text(text):
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=f"""
Verbessere den Text stilistisch.

REGELN:
- Gib GENAU NUR den finalen Text zurück
- KEINE Erklärungen
- KEINE Varianten
- KEIN Markdown
- NICHT kürzen
- Inhalt exakt gleich lassen

Text:
{text}
"""
    )

    return response.text.strip().replace("\n", " ")


# Dateien durchgehen
for filename in os.listdir(INPUT_FOLDER):

    if not filename.endswith(".txt"):
        continue

    input_path = os.path.join(INPUT_FOLDER, filename)
    output_path = os.path.join(OUTPUT_FOLDER, filename)

    # Skip wenn schon fertig
    if os.path.exists(output_path):
        print(f"Überspringe {filename}")
        continue

    print(f"Verarbeite {filename}")

    with open(input_path, "r", encoding="utf-8") as f:
        text = f.read()

    try:
        refined = refine_text(text)

        with open(output_path, "w", encoding="utf-8") as f:
            f.write(refined)

        time.sleep(0.5)  # wichtig gegen Rate Limit

    except Exception as e:
        print(f"Fehler bei {filename}: {e}")