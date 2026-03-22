import customtkinter as ctk
import asyncio
import pandas as pd
import os
import requests
import threading
import urllib.parse
from playwright.async_api import async_playwright
from playwright_stealth import stealth_async  # Korrekte Import

# --- KONFIGURATION ---
BRAVE_PATH = r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe"
USER_DATA_DIR = os.path.join(os.environ["USERPROFILE"], "Desktop", "Brave_Automation_Profile")
DOWNLOAD_FOLDER = "produkt_bilder"

if not os.path.exists(DOWNLOAD_FOLDER):
    os.makedirs(DOWNLOAD_FOLDER)

class AutoScraperApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Fulltech Auto-Finder & Extractor")
        self.geometry("700x650")

        self.label = ctk.CTkLabel(self, text="Modellnamen eingeben (z.B. FH7, FC24):", font=("Arial", 14))
        self.label.pack(pady=10)

        self.textbox = ctk.CTkTextbox(self, width=600, height=300)
        self.textbox.insert("1.0", "FH7\nFC24")
        self.textbox.pack(pady=10)

        self.start_button = ctk.CTkButton(self, text="Modelle finden & Bilder laden", command=self.start_process, fg_color="blue")
        self.start_button.pack(pady=20)

        self.status_label = ctk.CTkLabel(self, text="Status: Bereit", text_color="gray")
        self.status_label.pack(pady=10)

    def download_img(self, url, name):
        try:
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                file_path = os.path.join(DOWNLOAD_FOLDER, f"{name}.jpg")
                with open(file_path, 'wb') as f:
                    f.write(response.content)
                return file_path
        except: return "Fehler"

    def start_process(self):
        modelle = self.textbox.get("1.0", "end-1c").split("\n")
        modelle = [m.strip() for m in modelle if m.strip()]
        if not modelle: return
        threading.Thread(target=lambda: asyncio.run(self.run_auto_scraper(modelle)), daemon=True).start()

    async def run_auto_scraper(self, modelle):
        self.status_label.configure(text="Status: Brave startet...", text_color="orange")
        
        async with async_playwright() as p:
            context = await p.chromium.launch_persistent_context(
                user_data_dir=USER_DATA_DIR,
                executable_path=BRAVE_PATH,
                headless=False,
                args=["--disable-blink-features=AutomationControlled"]
            )
            page = context.pages[0]
            
                        # Stealth aktivieren
            await stealth_async(page) 
            
            final_results = []

            for i, model in enumerate(modelle):
                self.status_label.configure(text=f"Suche nach {model} ({i+1}/{len(modelle)})")
                search_query = urllib.parse.quote(f"site:cimri.com Fulltech {model}")
                google_url = f"https://www.google.com/search?q={search_query}"
                
                try:
                    await page.goto(google_url, wait_until="domcontentloaded")
                    first_link = await page.query_selector('a[href*="cimri.com"]')
                    if not first_link: continue
                    
                    target_url = await first_link.get_attribute('href')
                    await page.goto(target_url, wait_until="domcontentloaded")
                    await asyncio.sleep(2)

                    data = await page.evaluate('''() => {
                        const img = document.querySelector('img[src*="cdn"], .body-img, [class*="product-image"]');
                        const price = document.querySelector('[class*="price"]');
                        const title = document.querySelector('h1, h3');
                        return {
                            "Titel": title ? title.innerText : "Kein Titel",
                            "Preis": price ? price.innerText : "Kein Preis",
                            "Bild_URL": img ? img.src : null
                        };
                    }''')

                    if data["Bild_URL"]:
                        self.download_img(data["Bild_URL"], model)
                    
                    data["Modell"] = model
                    final_results.append(data)

                except Exception as e:
                    print(f"Fehler bei {model}: {e}")

            df = pd.DataFrame(final_results)
            df.to_excel("Automatisches_Ergebnis.xlsx", index=False)
            self.status_label.configure(text="✅ Fertig! Excel & Bilder erstellt.", text_color="green")
            await context.close()

if __name__ == "__main__":
    app = AutoScraperApp()
    app.mainloop()