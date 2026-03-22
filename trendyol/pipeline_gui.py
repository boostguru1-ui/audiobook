"""
Moderne GUI für die Produkt-Pipeline
Integriert alle Funktionen in einer benutzerfreundlichen Oberfläche
"""

import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
import threading
import os
import json
import pandas as pd
from datetime import datetime
import subprocess
import sys

class Tooltip:
    """A simple tooltip for tkinter widgets."""

    def __init__(self, widget, text, delay=500):
        self.widget = widget
        self.text = text
        self.delay = delay
        self.tipwindow = None
        self.id = None
        widget.bind("<Enter>", self._enter)
        widget.bind("<Leave>", self._leave)
        widget.bind("<Motion>", self._motion)

    def _enter(self, event=None):
        self._schedule()

    def _leave(self, event=None):
        self._unschedule()
        self._hidetip()

    def _motion(self, event=None):
        # Keep the tooltip positioned near the cursor (optional)
        if self.tipwindow:
            x = event.x_root + 10
            y = event.y_root + 10
            self.tipwindow.wm_geometry(f"+{x}+{y}")

    def _schedule(self):
        self._unschedule()
        self.id = self.widget.after(self.delay, self._showtip)

    def _unschedule(self):
        if self.id:
            self.widget.after_cancel(self.id)
            self.id = None

    def _showtip(self):
        if self.tipwindow or not self.text:
            return
        x = self.widget.winfo_rootx() + 20
        y = self.widget.winfo_rooty() + self.widget.winfo_height() + 1
        self.tipwindow = tw = tk.Toplevel(self.widget)
        tw.wm_overrideredirect(True)
        tw.wm_geometry(f"+{x}+{y}")
        label = tk.Label(
            tw,
            text=self.text,
            justify=tk.LEFT,
            background="#ffffe0",
            relief=tk.SOLID,
            borderwidth=1,
            font=("tahoma", "8", "normal"),
        )
        label.pack(ipadx=4, ipady=2)

    def _hidetip(self):
        if self.tipwindow:
            self.tipwindow.destroy()
            self.tipwindow = None

# Pipeline Module importieren
try:
    from run_pipeline import ProductPipeline
    from config import config
    PIPELINE_AVAILABLE = True
except ImportError as e:
    print(f"Pipeline Module nicht verfügbar: {e}")
    PIPELINE_AVAILABLE = False

# GUI Theme konfigurieren
ctk.set_appearance_mode("dark")  # Dark mode
ctk.set_default_color_theme("blue")  # Blue theme

class PipelineGUI(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("Product Pipeline Manager")
        self.geometry("1200x800")
        
        # Variablen
        self.pdf_path = tk.StringVar(value=config.pdf_path if os.path.exists(config.pdf_path) else "")
        self.output_dir = tk.StringVar(value="output")
        self.exports_dir = tk.StringVar(value="exports")
        self.upload_enabled = tk.BooleanVar(value=False)
        self.marketplace = tk.StringVar(value="trendyol")
        
        # GUI aufbauen
        self.setup_ui()
        
        # Logging Text Widget
        self.log_text = None
        
    def setup_ui(self):
        """Baut die Benutzeroberfläche auf."""
        # Haupt-Layout
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        # Linke Sidebar
        self.sidebar_frame = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(8, weight=1)
        
        # Logo/Title
        self.logo_label = ctk.CTkLabel(
            self.sidebar_frame, 
            text="Product Pipeline",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 10))
        
        # Buttons
        self.btn_select_pdf = ctk.CTkButton(
            self.sidebar_frame, 
            text="PDF auswählen",
            command=self.select_pdf_file
        )
        self.btn_select_pdf.grid(row=1, column=0, padx=20, pady=10)
        
        self.btn_test_system = ctk.CTkButton(
            self.sidebar_frame, 
            text="System testen",
            command=self.test_system
        )
        self.btn_test_system.grid(row=2, column=0, padx=20, pady=10)
        
        self.btn_run_extraction = ctk.CTkButton(
            self.sidebar_frame, 
            text="PDF extrahieren",
            command=lambda: self.run_pipeline_step("extract")
        )
        self.btn_run_extraction.grid(row=3, column=0, padx=20, pady=10)
        
        self.btn_run_enrichment = ctk.CTkButton(
            self.sidebar_frame, 
            text="Web-Daten holen",
            command=lambda: self.run_pipeline_step("enrich")
        )
        self.btn_run_enrichment.grid(row=4, column=0, padx=20, pady=10)
        
        self.btn_run_full = ctk.CTkButton(
            self.sidebar_frame, 
            text="Vollständige Pipeline",
            command=lambda: self.run_pipeline_step("full")
        )
        self.btn_run_full.grid(row=5, column=0, padx=20, pady=10)
        
        # Checkbox für Upload
        self.checkbox_upload = ctk.CTkCheckBox(
            self.sidebar_frame,
            text="Upload aktivieren",
            variable=self.upload_enabled
        )
        self.checkbox_upload.grid(row=6, column=0, padx=20, pady=10)
        
        # Marketplace Auswahl
        self.marketplace_label = ctk.CTkLabel(
            self.sidebar_frame,
            text="Marktplatz:"
        )
        self.marketplace_label.grid(row=7, column=0, padx=20, pady=(10, 0))
        
        self.marketplace_combo = ctk.CTkComboBox(
            self.sidebar_frame,
            values=["trendyol", "hepsiburada", "beide"],
            variable=self.marketplace
        )
        self.marketplace_combo.grid(row=8, column=0, padx=20, pady=(0, 10))
        
        # Trendyol Monitoring Button
        self.btn_check_batches = ctk.CTkButton(
            self.sidebar_frame, 
            text="Batch Status prüfen",
            command=self.check_batch_status
        )
        self.btn_check_batches.grid(row=9, column=0, padx=20, pady=10)
        
        # Ergebnisse anzeigen Button
        self.btn_show_results = ctk.CTkButton(
            self.sidebar_frame, 
            text="Ergebnisse anzeigen",
            command=self.show_results
        )
        self.btn_show_results.grid(row=10, column=0, padx=20, pady=10)
        
        # Bildoptimierung Button
        self.btn_optimize_images = ctk.CTkButton(
            self.sidebar_frame, 
            text="Bilder optimieren",
            command=self.optimize_images
        )
        self.btn_optimize_images.grid(row=11, column=0, padx=20, pady=10)
        
        # Exit Button
        self.btn_exit = ctk.CTkButton(
            self.sidebar_frame, 
            text="Beenden",
            command=self.quit,
            fg_color="transparent",
            border_width=2,
            text_color=("gray10", "#DCE4EE")
        )
        self.btn_exit.grid(row=12, column=0, padx=20, pady=20)

        # Tooltips (Mouse-over-Hilfe)
        Tooltip(self.btn_select_pdf, "Wähle die Eingangs-PDF für die Pipeline aus.")
        Tooltip(self.btn_test_system, "Führt einen kurzen Systemtest aus und zeigt mögliche Fehler an.")
        Tooltip(self.btn_run_extraction, "Extrahiert Daten aus der PDF und speichert sie als JSON.")
        Tooltip(self.btn_run_enrichment, "Erweitert extrahierte Daten mit Informationen aus dem Web.")
        Tooltip(self.btn_run_full, "Führt die komplette Pipeline aus (Extraktion + Enrichment + optionaler Upload).")
        Tooltip(self.checkbox_upload, "Aktiviert den Upload der Ergebnisse in den ausgewählten Marktplatz.")
        Tooltip(self.marketplace_combo, "Wähle, auf welchen Marktplatz die Produkte hochgeladen werden sollen.")
        Tooltip(self.btn_check_batches, "Prüft den aktuellen Status der zuletzt hochgeladenen Produkt-Batches.")
        Tooltip(self.btn_show_results, "Öffnet eine Übersicht der erzeugten Ausgabedateien und erlaubt das Öffnen der aktuellsten Excel-Datei.")
        Tooltip(self.btn_exit, "Beendet die Anwendung.")
        
        # Hauptbereich
        self.main_frame = ctk.CTkFrame(self, corner_radius=0)
        self.main_frame.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        self.main_frame.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_rowconfigure(1, weight=1)
        
        # Status Panel
        self.status_frame = ctk.CTkFrame(self.main_frame)
        self.status_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 5))
        self.status_frame.grid_columnconfigure(1, weight=1)
        
        self.status_label = ctk.CTkLabel(
            self.status_frame,
            text="Status: Bereit",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        self.status_label.grid(row=0, column=0, padx=10, pady=10)
        
        self.pdf_label = ctk.CTkLabel(
            self.status_frame,
            textvariable=self.pdf_path,
            wraplength=400
        )
        self.pdf_label.grid(row=0, column=1, padx=10, pady=10, sticky="w")
        
        # Logging Bereich
        self.log_frame = ctk.CTkFrame(self.main_frame)
        self.log_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=(5, 10))
        self.log_frame.grid_columnconfigure(0, weight=1)
        self.log_frame.grid_rowconfigure(0, weight=1)
        
        self.log_text = scrolledtext.ScrolledText(
            self.log_frame,
            wrap=tk.WORD,
            width=80,
            height=25,
            font=("Consolas", 10),
            bg="#2b2b2b",
            fg="white",
            insertbackground="white"
        )
        self.log_text.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        
        # Progress Bar
        self.progress_bar = ctk.CTkProgressBar(self.main_frame)
        self.progress_bar.grid(row=2, column=0, sticky="ew", padx=10, pady=(0, 10))
        self.progress_bar.set(0)
        
        # Initial Log
        self.log("Product Pipeline GUI gestartet")
        self.log(f"PDF: {self.pdf_path.get()}")
        
    def select_pdf_file(self):
        """Öffnet Dialog zur PDF-Auswahl."""
        file_path = filedialog.askopenfilename(
            title="PDF Datei auswählen",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")]
        )
        if file_path:
            self.pdf_path.set(file_path)
            self.log(f"PDF ausgewählt: {file_path}")
            
    def test_system(self):
        """Führt Systemtest aus."""
        self.log("Starte Systemtest...")
        self.status_label.configure(text="Status: Systemtest läuft...", text_color="orange")
        
        def run_test():
            try:
                # Test-Skript ausführen
                result = subprocess.run(
                    [sys.executable, "test_system.py"],
                    capture_output=True,
                    text=True,
                    encoding="utf-8"
                )
                
                self.log(result.stdout)
                if result.stderr:
                    self.log(f"FEHLER: {result.stderr}")
                
                self.status_label.configure(text="Status: Systemtest abgeschlossen", text_color="green")
                
            except Exception as e:
                self.log(f"Fehler beim Systemtest: {e}")
                self.status_label.configure(text="Status: Fehler", text_color="red")
        
        # In Thread ausführen
        threading.Thread(target=run_test, daemon=True).start()
        
    def run_pipeline_step(self, step):
        """Führt einen Pipeline-Schritt aus."""
        if not self.pdf_path.get() or not os.path.exists(self.pdf_path.get()):
            messagebox.showerror("Fehler", "Bitte zuerst eine PDF-Datei auswählen!")
            return
        
        self.log(f"Starte Pipeline Schritt: {step}")
        
        if step == "extract":
            self.status_label.configure(text="Status: PDF-Extraktion läuft...", text_color="orange")
            command = [sys.executable, "run_pipeline.py", "--pdf", self.pdf_path.get(), "--no-upload"]
            
        elif step == "enrich":
            self.status_label.configure(text="Status: Web-Enrichment läuft...", text_color="orange")
            command = [sys.executable, "run_pipeline.py", "--pdf", self.pdf_path.get(), "--no-upload"]
            
        elif step == "full":
            if self.upload_enabled.get():
                self.status_label.configure(text="Status: Vollständige Pipeline mit Upload läuft...", text_color="orange")
                command = [sys.executable, "run_pipeline.py", "--pdf", self.pdf_path.get()]
            else:
                self.status_label.configure(text="Status: Vollständige Pipeline läuft...", text_color="orange")
                command = [sys.executable, "run_pipeline.py", "--pdf", self.pdf_path.get(), "--no-upload"]
        
        def run_pipeline():
            try:
                self.progress_bar.start()
                
                # Pipeline ausführen
                process = subprocess.Popen(
                    command,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    encoding="utf-8",
                    bufsize=1,
                    universal_newlines=True
                )
                
                # Output in Echtzeit anzeigen
                for line in process.stdout:
                    self.log(line.strip())
                    self.update_idletasks()  # GUI aktualisieren
                
                process.wait()
                
                self.progress_bar.stop()
                self.progress_bar.set(0)
                
                if process.returncode == 0:
                    self.status_label.configure(text="Status: Erfolgreich abgeschlossen", text_color="green")
                    self.log("Pipeline erfolgreich abgeschlossen!")
                else:
                    self.status_label.configure(text="Status: Fehler aufgetreten", text_color="red")
                    self.log(f"Pipeline fehlgeschlagen mit Code: {process.returncode}")
                    
            except Exception as e:
                self.log(f"Fehler: {e}")
                self.status_label.configure(text="Status: Fehler", text_color="red")
                self.progress_bar.stop()
        
        # In Thread ausführen
        threading.Thread(target=run_pipeline, daemon=True).start()
        
    def check_batch_status(self):
        """Prüft den Status von Trendyol Batches."""
        self.log("Prüfe Trendyol Batch Status...")
        self.status_label.configure(text="Status: Prüfe Batches...", text_color="orange")
        
        def run_check():
            try:
                import requests
                import base64
                
                # API Credentials aus config
                from config import config
                
                seller_id = config.trendyol_seller_id
                api_key = config.trendyol_api_key
                api_secret = config.trendyol_api_secret
                base_url = config.trendyol_base_url
                
                if not all([seller_id, api_key, api_secret]):
                    self.log("ERROR: Trendyol API Keys nicht konfiguriert!")
                    self.status_label.configure(text="Status: API Keys fehlen", text_color="red")
                    return
                
                # Basic Auth Token
                credentials = f"{api_key}:{api_secret}"
                encoded = base64.b64encode(credentials.encode()).decode()
                auth_token = f"Basic {encoded}"
                
                headers = {
                    'Content-Type': 'application/json',
                    'User-Agent': 'ProductUploader/1.0',
                    'Authorization': auth_token
                }
                
                # Batches abrufen
                self.log(f"Verbinde mit Trendyol API: {base_url}")
                
                # Versuche verschiedene Batch-Endpoints
                endpoints = [
                    f"{base_url}/integration/product/sellers/{seller_id}/products/batch-requests",
                    f"{base_url}/integration/sellers/{seller_id}/batch-requests",
                ]
                
                batches_found = False
                
                for endpoint in endpoints:
                    try:
                        self.log(f"Versuche Endpoint: {endpoint}")
                        response = requests.get(endpoint, headers=headers, timeout=30)
                        
                        if response.status_code == 200:
                            batches = response.json()
                            if isinstance(batches, list) and batches:
                                self.log(f"Gefunden: {len(batches)} Batches")
                                
                                # Neuesten Batch
                                latest_batch = max(batches, key=lambda x: x.get('createdDate', 0))
                                
                                batch_id = latest_batch.get('batchRequestId', latest_batch.get('id', 'N/A'))
                                status = latest_batch.get('status', 'UNKNOWN')
                                created_date = latest_batch.get('createdDate')
                                
                                from datetime import datetime
                                if created_date:
                                    created_str = datetime.fromtimestamp(created_date/1000).strftime('%Y-%m-%d %H:%M:%S')
                                else:
                                    created_str = 'N/A'
                                
                                self.log(f"\nNEUESTER BATCH:")
                                self.log(f"  ID: {batch_id}")
                                self.log(f"  Status: {status}")
                                self.log(f"  Erstellt: {created_str}")
                                
                                # Status interpretieren
                                if status in ['SUCCESS', 'COMPLETED']:
                                    self.log(f"  \nBATCH ERFOLGREICH!")
                                    self.log(f"  Produkte sollten im Seller Center sein.")
                                    self.status_label.configure(text="Status: Batch erfolgreich", text_color="green")
                                elif status in ['PENDING', 'PROCESSING']:
                                    self.log(f"  \nBATCH IN BEARBEITUNG")
                                    self.log(f"  Warten Sie 15-60 Minuten.")
                                    self.status_label.configure(text="Status: Batch in Bearbeitung", text_color="orange")
                                elif status in ['FAILED', 'ERROR']:
                                    self.log(f"  \nBATCH FEHLGESCHLAGEN")
                                    self.log(f"  Prüfen Sie die Fehlerdetails.")
                                    self.status_label.configure(text="Status: Batch fehlgeschlagen", text_color="red")
                                else:
                                    self.log(f"  \nStatus unbekannt: {status}")
                                    self.status_label.configure(text=f"Status: {status}", text_color="yellow")
                                
                                batches_found = True
                                break
                            else:
                                self.log(f"Keine Batches gefunden oder leere Liste")
                        else:
                            self.log(f"Endpoint {endpoint}: Status {response.status_code}")
                            
                    except Exception as e:
                        self.log(f"Fehler bei Endpoint {endpoint}: {e}")
                
                if not batches_found:
                    self.log("\nKEINE BATCHES GEFUNDEN")
                    self.log("Mögliche Gründe:")
                    self.log("1. Noch keine Produkte hochgeladen")
                    self.log("2. Falscher API Endpoint")
                    self.log("3. Rate Limit aktiv (warten 15-30 min)")
                    self.status_label.configure(text="Status: Keine Batches gefunden", text_color="yellow")
                
                self.log("\nSeller Center prüfen:")
                self.log("https://seller.trendyol.com")
                self.log("Sektion: Products → Pending Approval")
                
            except Exception as e:
                self.log(f"Fehler beim Batch Check: {e}")
                self.status_label.configure(text="Status: Fehler", text_color="red")
        
        # In Thread ausführen
        threading.Thread(target=run_check, daemon=True).start()
    
    def optimize_images(self):
        """Optimiert Bilder für Trendyol Upload."""
        self.log("Starte Bildoptimierung für Trendyol...")
        self.status_label.configure(text="Status: Bilder optimieren...", text_color="orange")
        
        def run_optimization():
            try:
                # Prüfen ob produkt_bilder existiert
                if not os.path.exists("produkt_bilder"):
                    self.log("FEHLER: Ordner 'produkt_bilder' nicht gefunden!")
                    self.log("Führen Sie zuerst die PDF-Extraktion aus.")
                    self.status_label.configure(text="Status: Keine Bilder gefunden", text_color="red")
                    return
                
                # Bildoptimierungs-Skript importieren
                sys.path.append(os.path.dirname(os.path.abspath(__file__)))
                from image_optimizer import optimize_images_for_trendyol
                
                # Optimierung durchführen
                optimized, errors = optimize_images_for_trendyol()
                
                self.log(f"\nBILDOPTIMIERUNG ABGESCHLOSSEN:")
                self.log(f"  Erfolgreich optimiert: {optimized} Bilder")
                self.log(f"  Fehler: {errors} Bilder")
                self.log(f"  Optimierte Bilder in: optimized_images/")
                
                if errors == 0:
                    self.status_label.configure(text="Status: Bilder optimiert", text_color="green")
                    self.log("✅ Alle Bilder erfolgreich optimiert!")
                else:
                    self.status_label.configure(text="Status: Teilweise Fehler", text_color="yellow")
                    self.log("⚠️  Einige Bilder konnten nicht optimiert werden")
                
                # Weiße Hintergründe erstellen (optional)
                if optimized > 0:
                    self.log("\nErstelle Versionen mit weißem Hintergrund...")
                    from image_optimizer import create_white_background_images
                    create_white_background_images("optimized_images", "white_background_images")
                    self.log("✅ Weiße Hintergrund-Versionen erstellt")
                    
            except ImportError as e:
                self.log(f"FEHLER: image_optimizer.py nicht gefunden: {e}")
                self.status_label.configure(text="Status: Optimizer fehlt", text_color="red")
            except Exception as e:
                self.log(f"FEHLER bei Bildoptimierung: {e}")
                self.status_label.configure(text="Status: Fehler", text_color="red")
        
        # In Thread ausführen
        threading.Thread(target=run_optimization, daemon=True).start()
    
    def show_results(self):
        """Zeigt die Ergebnisse an."""
        self.log("Zeige Ergebnisse...")
        
        results = {
            "output": {"path": "output", "files": []},
            "exports": {"path": "exports", "files": []},
            "images": {"path": "produkt_bilder", "files": []},
            "optimized_images": {"path": "optimized_images", "files": []},
            "white_background": {"path": "white_background_images", "files": []}
        }
        
        for key in results:
            path = results[key]["path"]
            if os.path.exists(path):
                files = os.listdir(path)
                results[key]["files"] = files
                self.log(f"{path}/: {len(files)} Dateien")
                for file in files[:5]:  # Erste 5 Dateien zeigen
                    self.log(f"  - {file}")
                if len(files) > 5:
                    self.log(f"  ... und {len(files)-5} weitere")
            else:
                self.log(f"{path}/: Ordner existiert nicht")
        
        # Excel Datei öffnen wenn vorhanden
        if os.path.exists("exports"):
            excel_files = [f for f in os.listdir("exports") if f.endswith('.xlsx')]
            if excel_files:
                latest_excel = max(excel_files, key=lambda f: os.path.getmtime(os.path.join("exports", f)))
                self.log(f"\nNeueste Excel Datei: {latest_excel}")
                
                # Optional: Excel öffnen
                if messagebox.askyesno("Excel öffnen", "Möchten Sie die Excel-Datei öffnen?"):
                    excel_path = os.path.join("exports", latest_excel)
                    os.startfile(excel_path)
        
    def log(self, message):
        """Fügt eine Nachricht zum Log hinzu."""
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_message = f"[{timestamp}] {message}"
        
        if self.log_text:
            self.log_text.insert(tk.END, log_message + "\n")
            self.log_text.see(tk.END)  # Automatisch scrollen
            self.log_text.update()
        else:
            print(log_message)
        
    def on_closing(self):
        """Wird aufgerufen wenn Fenster geschlossen wird."""
        self.log("GUI wird geschlossen...")
        self.quit()

def main():
    """Hauptfunktion."""
    app = PipelineGUI()
    app.protocol("WM_DELETE_WINDOW", app.on_closing)
    app.mainloop()

if __name__ == "__main__":
    main()