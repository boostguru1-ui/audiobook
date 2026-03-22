import asyncio
from playwright.async_api import async_playwright
import pandas as pd
import os

class WebScraper:
    def __init__(self, github_user="boostguru1-ui", headless=False):
        self.github_user = github_user
        self.headless = headless
        # Die Basis-URL für die Suche
        self.base_url = "https://www.7go.com.tr/urunara?q="

    async def fetch_product_data(self, brand, model):
        """Holt Daten von 7go mit Tarnung."""
        async with async_playwright() as p:
            user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
            browser = await p.chromium.launch(headless=self.headless)
            context = await browser.new_context(user_agent=user_agent, locale="tr-TR")
            page = await context.new_page()
            
            # Suche nach dem Modell
            search_url = f"{self.base_url}{model}"
            
            try:
                await page.goto(search_url, timeout=60000, wait_until="domcontentloaded")
                await asyncio.sleep(2) 

                first_product = await page.query_selector(".product-item a, .product-image a")
                if first_product:
                    await first_product.click()
                    await page.wait_for_load_state("networkidle")

                name_el = await page.query_selector("h1")
                web_name = await name_el.inner_text() if name_el else f"{brand} {model}"

                price_el = await page.query_selector(".product-price, .current-price")
                web_price_text = await price_el.inner_text() if price_el else "0.0"
                web_price = "".join(filter(lambda x: x.isdigit() or x == ',', web_price_text)).replace(',', '.')

                await browser.close()
                return {
                    "title": web_name.strip(),
                    "listPrice": float(web_price) if web_price else 0.0,
                    "salePrice": float(web_price) if web_price else 0.0,
                    "short_description": "Qualitätsprodukt",
                    "description": "Details auf Anfrage",
                    "images": f"https://raw.githubusercontent.com/{self.github_user}/produkt-bilder/main/{model}.png"
                }
            except Exception as e:
                print(f"Fehler bei {model}: {e}")
                await browser.close()
                return None

    async def enrich_csv(self, input_csv=None, output_csv=None):
        """Repariert die Pfade und startet das Scraping."""
        # Projekt-Wurzelverzeichnis finden
        project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        
        # PFADE FESTLEGEN (Damit keine URLs als Pfad genutzt werden!)
        real_input = os.path.join(project_root, "data", "exports", "temp_raw.csv")
        real_output = os.path.join(project_root, "data", "exports", "trendyol_final.csv")

        print(f"[DEBUG] Lese von: {real_input}")
        print(f"[DEBUG] Speichere in: {real_output}")

        if not os.path.exists(real_input):
            print(f"FEHLER: Eingabedatei fehlt!")
            return

        try:
            df = pd.read_csv(real_input, sep=None, engine='python')
            # Spalte 'Modell' suchen
            col = next((c for c in df.columns if 'modell' in c.lower()), None)
            
            if not col:
                print(f"FEHLER: Spalte 'Modell' nicht gefunden!")
                return

            for index, row in df.iterrows():
                model_id = str(row[col]).strip()
                if pd.isna(row.get('title')) or row.get('title') == "":
                    print(f"-> Suche auf 7go: {model_id}")
                    data = await self.fetch_product_data("FULLTECH", model_id)
                    if data:
                        for key, val in data.items():
                            df.at[index, key] = val
                        df.to_csv(real_output, index=False, sep=',', encoding='utf-8-sig')
            
            print(">>> SCRAPING ERFOLGREICH BEENDET!")
        except Exception as e:
            print(f"Unerwarteter Fehler im Scraper: {e}")