import asyncio
import pdfplumber
import re
import pandas as pd
import os
from playwright.async_api import async_playwright

# --- KONFIGURATION (Hier anpassen) ---
BRAVE_PATH = r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe"
USER_DATA_DIR = os.path.join(os.environ["USERPROFILE"], "Desktop", "Brave_Automation_Profile")
PDF_FILE = "FULLTECH&AUHMA_D_LİSTE_03.03.2026.pdf"
OUTPUT_EXCEL = "Cimri_Extraktion_Ergebnis.xlsx"

def get_models_from_pdf(path):
    print("Extrahiere Modelle aus PDF...")
    models = []
    try:
        with pdfplumber.open(path) as pdf:
            for page in pdf.pages:
                text = page.extract_text()
                if text:
                    # Findet Modellnummern (z.B. FH7, FC24, AHB-03)
                    found = re.findall(r'\b[A-Z]{2,}\d*[-]?\d+\b', text)
                    models.extend(found)
        unique_models = list(set(models))
        print(f"{len(unique_models)} verschiedene Modelle gefunden.")
        return unique_models
    except Exception as e:
        print(f"Fehler beim Lesen der PDF: {e}")
        return []

async def run_extractor():
    modelle = get_models_from_pdf(PDF_FILE)
    if not modelle:
        return

    async with async_playwright() as p:
        # Wir starten deinen Brave Browser
        try:
            context = await p.chromium.launch_persistent_context(
                user_data_dir=USER_DATA_DIR,
                executable_path=BRAVE_PATH,
                headless=False,
                args=["--disable-blink-features=AutomationControlled"]
            )
        except Exception as e:
            print(f"Fehler beim Starten von Brave: {e}")
            print("Stelle sicher, dass ALLE Brave-Fenster geschlossen sind!")
            return
        
        page = context.pages[0]
        results = []

        print("\n--- SCRAPING STARTET ---")
        print("Falls Cloudflare erscheint, klicke bitte händisch auf das Häkchen!")

        for model in modelle:
            # Suche bei Cimri (Marke + Modell)
            url = f"https://www.cimri.com/arama?q=Fulltech {model}"
            
            try:
                await page.goto(url, wait_until="domcontentloaded", timeout=30000)
                
                # Warte auf das erste Produkt (bis zu 10 Sek)
                try:
                    await page.wait_for_selector('article, [class*="product-card"]', timeout=10000)
                except:
                    print(f"Kein Treffer für {model}")
                    continue

                # Daten extrahieren
                data = await page.evaluate('''() => {
                    const card = document.querySelector('article') || document.querySelector('[class*="product-card"]');
                    if (!card) return null;
                    
                    return {
                        "Titel": card.querySelector('h3')?.innerText || "Kein Titel",
                        "Preis": card.querySelector('[class*="price"]')?.innerText || "Kein Preis",
                        "Bild_URL": card.querySelector('img')?.src || "Kein Bild"
                    };
                }''')
                
                if data:
                    data["Modell_aus_PDF"] = model
                    results.append(data)
                    print(f"Gefunden: {model} -> {data['Titel']}")
                
                await asyncio.sleep(2) # Pause gegen Bot-Erkennung

            except Exception as e:
                print(f"Fehler bei Modell {model}")

        # Speichern
        df = pd.DataFrame(results)
        df.to_excel(OUTPUT_EXCEL, index=False)
        print(f"\n--- FERTIG! ---")
        print(f"Ergebnisse gespeichert in: {OUTPUT_EXCEL}")
        
        await context.close()

if __name__ == "__main__":
    asyncio.run(run_extractor())