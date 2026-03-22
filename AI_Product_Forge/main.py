import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
import threading
import asyncio
import os
from datetime import datetime
import pandas as pd

# Importiere deine neuen Schmiede-Module
from core.pdf_processor import PDFProcessor
from core.web_scraper import WebScraper
from core.publisher import Publisher

class ProductForgeGUI(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("AI Product Forge v2.0 - Zentralverwaltung")
        self.geometry("1100x700")
        
        # Initialisierung der Logik
        self.pdf_processor = PDFProcessor()
        self.scraper = WebScraper(headless=False)
        self.publisher = Publisher()

        # Variablen
        self.selected_pdfs = []
        self.scraping_url = tk.StringVar(value="https://www.cimri.com/arama?q={brand}+{model}")

        self.setup_ui()

    def setup_ui(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # --- Sidebar ---
        self.sidebar = ctk.CTkFrame(self, width=250, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        
        self.logo = ctk.CTkLabel(self.sidebar, text="AI-SCHMIEDE", font=ctk.CTkFont(size=22, weight="bold"))
        self.logo.grid(row=0, column=0, padx=20, pady=30)

        self.btn_add = ctk.CTkButton(self.sidebar, text="PDFs auswählen", command=self.add_pdfs)
        self.btn_add.grid(row=1, column=0, padx=20, pady=10)

        self.btn_clear = ctk.CTkButton(self.sidebar, text="Liste leeren", fg_color="gray", command=self.clear_list)
        self.btn_clear.grid(row=2, column=0, padx=20, pady=10)

        self.label_platform = ctk.CTkLabel(self.sidebar, text="Ziel-Plattform:")
        self.label_platform.grid(row=4, column=0, padx=20, pady=(30, 0))
        self.platform_choice = ctk.CTkOptionMenu(self.sidebar, values=["Trendyol", "Excel_Only"])
        self.platform_choice.grid(row=5, column=0, padx=20, pady=10)

        self.btn_start = ctk.CTkButton(self.sidebar, text="SCHMIEDE STARTEN", fg_color="green", height=50, font=ctk.CTkFont(weight="bold"), command=self.start_pipeline)
        self.btn_start.grid(row=6, column=0, padx=20, pady=40)

        # --- Main Area ---
        self.main_content = ctk.CTkFrame(self, corner_radius=15)
        self.main_content.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        self.main_content.grid_columnconfigure(0, weight=1)

        self.label_files = ctk.CTkLabel(self.main_content, text="Warteschlange:", font=ctk.CTkFont(size=14))
        self.label_files.grid(row=0, column=0, padx=20, pady=(10, 0), sticky="w")
        
        self.file_list = tk.Listbox(self.main_content, height=6, bg="#2b2b2b", fg="white", borderwidth=0)
        self.file_list.grid(row=1, column=0, sticky="ew", padx=20, pady=10)

        self.label_url = ctk.CTkLabel(self.main_content, text="Scraping-Quelle (Platzhalter {brand}, {model}):")
        self.label_url.grid(row=2, column=0, padx=20, sticky="w")
        self.entry_url = ctk.CTkEntry(self.main_content, textvariable=self.scraping_url, width=500)
        self.entry_url.grid(row=3, column=0, padx=20, pady=5, sticky="ew")

        self.log_area = scrolledtext.ScrolledText(self.main_content, height=15, bg="#1a1a1a", fg="#00ff00", font=("Consolas", 10))
        self.log_area.grid(row=4, column=0, sticky="nsew", padx=20, pady=20)

    def add_pdfs(self):
        files = filedialog.askopenfilenames(filetypes=[("PDF Dateien", "*.pdf")])
        for f in files:
            if f not in self.selected_pdfs:
                self.selected_pdfs.append(f)
                self.file_list.insert(tk.END, os.path.basename(f))
        self.log(f"{len(files)} PDFs zur Liste hinzugefügt.")

    def clear_list(self):
        self.selected_pdfs = []
        self.file_list.delete(0, tk.END)
        self.log("Liste geleert.")

    def log(self, msg):
        ts = datetime.now().strftime("%H:%M:%S")
        self.log_area.insert(tk.END, f"[{ts}] {msg}\n")
        self.log_area.see(tk.END)

    def start_pipeline(self):
        if not self.selected_pdfs:
            messagebox.showwarning("Fehler", "Bitte wähle zuerst PDFs aus!")
            return
        
        # Starte in einem eigenen Thread, damit die GUI nicht einfriert
        thread = threading.Thread(target=self.process_logic, daemon=True)
        thread.start()

    def process_logic(self):
        try:
            self.log(">>> SCHRITT 1: PDF EXTRAKTION (Texte & Bilder)")
            all_extracted_data = []
            for pdf in self.selected_pdfs:
                self.log(f"Verarbeite: {os.path.basename(pdf)}...")
                data = self.pdf_processor.extract_all(pdf)
                all_extracted_data.extend(data)
            
            # Temporäre CSV speichern
            raw_csv = "data/exports/temp_raw.csv"
            pd.DataFrame(all_extracted_data).to_csv(raw_csv, index=False, sep=";")
            
            self.log(f">>> SCHRITT 2: WEB-ENRICHMENT (Scraping)")
            self.log("Brave wird gestartet... Bitte bleib unauffällig.")
            
            # Async Scraper im Thread ausführen
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            final_csv_path = loop.run_until_complete(
                self.scraper.enrich_csv(raw_csv, self.scraping_url.get())
            )

            self.log(f">>> SCHRITT 3: PUBLISHING ({self.platform_choice.get()})")
            output_file = self.publisher.process_for_platform(final_csv_path, self.platform_choice.get())

            self.log("="*30)
            self.log(f"FERTIG! Datei erstellt: {output_file}")
            self.log("="*30)
            messagebox.showinfo("Erfolg", f"Pipeline abgeschlossen!\nDatei: {output_file}")

        except Exception as e:
            self.log(f"FEHLER: {str(e)}")
            messagebox.showerror("Fehler", f"Ein Fehler ist aufgetreten: {e}")

if __name__ == "__main__":
    app = ProductForgeGUI()
    app.mainloop()