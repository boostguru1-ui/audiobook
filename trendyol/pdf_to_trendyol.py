import asyncio
import pdfplumber
import re
import pandas as pd
from playwright.async_api import async_playwright

# Konfiguration
PDF_FILE = "FULLTECH&AUHMA_D_LİSTE_03.03.2026.pdf"
OUTPUT_EXCEL = "Trendyol_Gescrapte_Daten.xlsx"

def get_models_from_pdf(path):
    print("Lese PDF Modelle aus...")
    models = []
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            text = page.extract_text()
            if text:
                # Findet Modellnummern wie FH7, FC24, ARP-003
                found = re.findall(r'([A-Z]{2,}\d*[-]?\d+)', text)
                models.extend(found)
    return list(set(models)) # Dubletten entfernen

async def scrape_product(page, model):
    search_url = f"https://www.trendyol.com/sr?q={model}"
    try:
        await page.goto(search_url, wait_until="networkidle")
        # Wir nehmen das erste Produkt in der Liste
        product_selector = ".p-card-wrppr"
        await page.wait_for_selector(product_selector, timeout=5000)
        
        data = await page.evaluate('''() => {
            const card = document.querySelector('.p-card-wrppr');
            return {
                "Trendyol_Titel": card.querySelector('.prdct-desc-cntnr-name').innerText,
                "Trendyol_Preis": card.querySelector('.prc-box-dscntd').innerText,
                "Bild_URL": card.querySelector('.p-card-img').getAttribute('src')
            };
        }''')
        data["Gesuchtes_Modell"] = model
        return data
    except:
        return {"Gesuchtes_Modell": model, "Trendyol_Titel": "Nicht gefunden", "Trendyol_Preis": "", "Bild_URL": ""}

async def main():
    models = get_models_from_pdf(PDF_FILE)
    print(f"{len(models)} Modelle in PDF gefunden. Starte Suche auf Trendyol...")

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
        page = await context.new_page()
        
        results = []
        for m in models[:10]: # Testweise erstmal nur die ersten 10
            print(f"Suche nach {m}...")
            res = await scrape_product(page, m)
            results.append(res)
            await asyncio.sleep(1) # Kurz warten, um nicht gesperrt zu werden

        df = pd.DataFrame(results)
        df.to_excel(OUTPUT_EXCEL, index=False)
        print(f"Fertig! Datei gespeichert: {OUTPUT_EXCEL}")
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())