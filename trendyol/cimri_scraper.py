import asyncio
import pdfplumber
import re
import pandas as pd
from playwright.async_api import async_playwright

# Konfiguration
PDF_FILE = "FULLTECH&AUHMA_D_LİSTE_03.03.2026.pdf"
OUTPUT_EXCEL = "Cimri_Produktdaten.xlsx"

def get_models_from_pdf(path):
    print("Lese Modelle aus PDF...")
    models = []
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            text = page.extract_text()
            if text:
                # Findet Modellnummern (z.B. FH7, FC24)
                found = re.findall(r'\b[A-Z]{2,}\d*[-]?\d+\b', text)
                models.extend(found)
    return list(set(models))

async def scrape_cimri(page, model):
    # Suche bei Cimri (Marke + Modell für Präzision)
    search_query = f"Fulltech {model}"
    url = f"https://www.cimri.com/arama?q={search_query}"
    
    try:
        print(f"Suche bei Cimri: {model}...")
        await page.goto(url, wait_until="domcontentloaded", timeout=30000)
        
        # Wir warten auf die Produktkarten
        await page.wait_for_selector('.s1899126-0', timeout=10000)
        
        data = await page.evaluate('''() => {
            // Cimri nutzt spezifische Klassen für die erste Karte
            const card = document.querySelector('.s1899126-0'); 
            if (!card) return null;
            
            return {
                "Cimri_Titel": card.querySelector('h3')?.innerText || "",
                "Preis_TL": card.querySelector('.s1f91o6-0')?.innerText || "",
                "Bild_URL": card.querySelector('img')?.getAttribute('src') || ""
            };
        }''')
        
        if data:
            data["Modell"] = model
            return data
    except Exception:
        return {"Modell": model, "Cimri_Titel": "Nicht gefunden", "Preis_TL": "", "Bild_URL": ""}

async def main():
    models = get_models_from_pdf(PDF_FILE)
    
    async with async_playwright() as p:
        # Wir lassen den Browser sichtbar, damit du siehst, was passiert
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
        )
        page = await context.new_page()
        
        results = []
        # Testlauf mit den ersten 10 Modellen
        for m in models[:10]:
            res = await scrape_cimri(page, m)
            results.append(res)
            await asyncio.sleep(2) # Kurze Pause

        df = pd.DataFrame(results)
        df.to_excel(OUTPUT_EXCEL, index=False)
        print(f"\nFertig! Daten wurden in '{OUTPUT_EXCEL}' gespeichert.")
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())