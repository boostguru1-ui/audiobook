import asyncio
import pandas as pd
from playwright.async_api import async_playwright

# --- KONFIGURATION ---
# Pfad zu deiner brave.exe (bitte prüfen!)
BRAVE_PATH = r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe"
# Ein Ordner, in dem Brave seine Profildaten kurz speichert
USER_DATA_DIR = r"C:\Users\admin\Desktop\Brave_Automation_Profile"

async def scrape_cimri_with_brave(model):
    async with async_playwright() as p:
        # Wir starten DEINEN Brave Browser
        context = await p.chromium.launch_persistent_context(
            user_data_dir=USER_DATA_DIR,
            executable_path=BRAVE_PATH,
            headless=False, # Wir MÜSSEN zusehen
            args=["--disable-blink-features=AutomationControlled"] # Versteckt den Bot-Status
        )
        
        page = context.pages[0]
        url = f"https://www.cimri.com/arama?q=Fulltech {model}"
        
        try:
            print(f"Suche nach {model}... Bitte löse das Cloudflare-Captcha im Fenster, falls es erscheint!")
            await page.goto(url, wait_until="domcontentloaded", timeout=60000)
            
            # Hier geben wir DIR 10 Sekunden Zeit, um händisch auf "Ich bin ein Mensch" zu klicken
            # Das Skript pausiert hier kurz
            await asyncio.sleep(5) 
            
            # Daten ziehen
            data = await page.evaluate('''() => {
                const card = document.querySelector('article') || document.querySelector('[class*="product-card"]');
                return {
                    "Titel": document.querySelector('h1')?.innerText || document.querySelector('h3')?.innerText,
                    "Bild_URL": document.querySelector('img')?.src,
                    "Preis": document.querySelector('[class*="price"]')?.innerText
                };
            }''')
            
            await context.close()
            return data
        except Exception as e:
            print(f"Fehler bei {model}: {e}")
            await context.close()
            return None

async def main():
    # Teste es mit einem Modell aus deiner Liste
    modell = "FH7" 
    ergebnis = await scrape_cimri_with_brave(modell)
    print("Gefundene Daten:", ergebnis)

if __name__ == "__main__":
    asyncio.run(main())