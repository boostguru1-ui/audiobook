import os
import tkinter as tk
from tkinter import filedialog, ttk, messagebox

# --- DUMMY LOGIK SCHUTZ ---
try:
    import torch
    # Versuche die Logik aus deiner Datei zu laden
    from hoerbuch_generator import Qwen3TTSModel, generate_audio_for_chunk
    HAS_LOGIC = True
except ImportError:
    HAS_LOGIC = False

class HoerbuchStudioGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("AI Hörbuch Studio - Dateimanager")
        self.root.geometry("700x850")
        
        # Pfad-Variablen
        self.input_dir = tk.StringVar(value="Ordner wählen...")
        self.output_dir = tk.StringVar(value=os.path.join(os.getcwd(), "output_audio"))
        self.ref_audio = tk.StringVar(value="ref_audio.wav")
        self.file_vars = {} # Hier speichern wir die Checkboxen

        self.create_widgets()

    def create_widgets(self):
        # 1. PFAD-EINSTELLUNGEN
        path_frame = ttk.LabelFrame(self.root, text=" 📂 Pfade & Quellen ", padding=15)
        path_frame.pack(fill="x", padx=15, pady=10)

        # Input Ordner (Mit automatischer Aktualisierung der Liste)
        ttk.Label(path_frame, text="Text-Chunks (TXT):").grid(row=0, column=0, sticky="w")
        ttk.Entry(path_frame, textvariable=self.input_dir, width=45).grid(row=0, column=1, padx=5)
        ttk.Button(path_frame, text="Wählen", command=self.browse_input).grid(row=0, column=2)

        # Output & Ref
        ttk.Label(path_frame, text="Speicherort (WAV):").grid(row=1, column=0, sticky="w", pady=5)
        ttk.Entry(path_frame, textvariable=self.output_dir, width=45).grid(row=1, column=1, padx=5)
        ttk.Button(path_frame, text="Wählen", command=lambda: self.output_dir.set(filedialog.askdirectory())).grid(row=1, column=2)

        # 2. DATEI-LISTE (Die Checkboxen)
        file_frame = ttk.LabelFrame(self.root, text=" 📄 Verfügbare Dateien im Ordner ", padding=15)
        file_frame.pack(fill="both", expand=True, padx=15, pady=10)

        # Scroll-Bereich für die Checkboxen
        self.canvas = tk.Canvas(file_frame, bg="white")
        self.scrollbar = ttk.Scrollbar(file_frame, orient="vertical", command=self.canvas.yview)
        self.scroll_content = tk.Frame(self.canvas, bg="white")

        self.scroll_window = self.canvas.create_window((0, 0), window=self.scroll_content, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        
        self.scroll_content.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

        # 3. REGLER
        settings_frame = ttk.LabelFrame(self.root, text=" 🎚️ Audio-Parameter ", padding=15)
        settings_frame.pack(fill="x", padx=15, pady=10)

        ttk.Label(settings_frame, text="Tempo:").grid(row=0, column=0, sticky="w")
        self.speed_val = tk.DoubleVar(value=1.0)
        ttk.Scale(settings_frame, from_=0.7, to=1.4, variable=self.speed_val, orient="horizontal").grid(row=0, column=1, sticky="ew", padx=10)
        ttk.Label(settings_frame, textvariable=self.speed_val).grid(row=0, column=2)

        # 4. START BUTTON
        self.btn_run = tk.Button(self.root, text="RENDERN STARTEN", bg="#28a745", fg="white", 
                                 font=("Arial", 12, "bold"), command=self.run_process, height=2)
        self.btn_run.pack(fill="x", padx=20, pady=20)

        # Initialer Scan (falls der Standardpfad existiert)
        self.update_checkboxes()

    def browse_input(self):
        directory = filedialog.askdirectory()
        if directory:
            self.input_dir.set(directory)
            self.update_checkboxes()

    def update_checkboxes(self):
        # 1. Alte Checkboxen löschen
        for widget in self.scroll_content.winfo_children():
            widget.destroy()
        self.file_vars = {}

        # 2. Neue Dateien scannen
        path = self.input_dir.get()
        if os.path.exists(path):
            files = sorted([f for f in os.listdir(path) if f.endswith(".txt")])
            if not files:
                tk.Label(self.scroll_content, text="Keine .txt Dateien gefunden!", fg="red", bg="white").pack()
            
            for f in files:
                var = tk.BooleanVar(value=True) # Standard: ausgewählt
                self.file_vars[f] = var
                tk.Checkbutton(self.scroll_content, text=f, variable=var, bg="white").pack(anchor="w")
        else:
            tk.Label(self.scroll_content, text="Bitte Ordner wählen...", bg="white").pack()

    def run_process(self):
        selected = [f for f, v in self.file_vars.items() if v.get()]
        if not selected:
            messagebox.showwarning("Fehler", "Bitte wähle Dateien aus!")
            return
            
        if not HAS_LOGIC:
            messagebox.showinfo("Vorschau", f"Echter Modus inaktiv.\nWürde jetzt {len(selected)} Dateien rendern.")
        else:
            messagebox.showinfo("Start", f"Rendering von {len(selected)} Dateien beginnt auf dem Server...")

if __name__ == "__main__":
    root = tk.Tk()
    app = HoerbuchStudioGUI(root)
    root.mainloop()