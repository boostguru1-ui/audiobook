import sys
import subprocess
import os
from PySide6.QtWidgets import (QApplication, QWidget, QPushButton, QVBoxLayout, 
                             QTextEdit, QComboBox, QLabel, QHBoxLayout, QFileDialog, QLineEdit, QSpinBox)

class PipelineUI(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("AI-Software-Schmiede: Pipeline Control")
        self.setGeometry(200, 200, 800, 850)
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)

        # Bereich 1: Input (Datei oder Ordner)
        input_group = QHBoxLayout()
        self.input_path = QLineEdit()
        self.input_path.setPlaceholderText("Wähle eine Datei oder einen Ordner...")
        
        btn_file = QPushButton("Datei wählen")
        btn_file.clicked.connect(self.select_input_file)
        
        btn_dir = QPushButton("Ordner wählen")
        btn_dir.clicked.connect(self.select_input_dir)
        
        input_group.addWidget(QLabel("Input:"))
        input_group.addWidget(self.input_path)
        input_group.addWidget(btn_file)
        input_group.addWidget(btn_dir)
        layout.addLayout(input_group)

        # Bereich 2: Output (Speicherort)
        output_group = QHBoxLayout()
        self.output_path = QLineEdit()
        self.output_path.setPlaceholderText("Wähle den Zielordner...")
        
        btn_output = QPushButton("Ziel wählen")
        btn_output.clicked.connect(self.select_output_dir)
        
        output_group.addWidget(QLabel("Output:"))
        output_group.addWidget(self.output_path)
        output_group.addWidget(btn_output)
        layout.addLayout(output_group)

        # Bereich 3: Einstellungen (Count / Sprache)
        settings_group = QHBoxLayout()
        self.chunk_count = QSpinBox()
        self.chunk_count.setRange(0, 5000)
        self.chunk_count.setValue(0)
        settings_group.addWidget(QLabel("Anzahl (z.B. Wörter/Chunks):"))
        settings_group.addWidget(self.chunk_count)
        
        self.lang_combo = QComboBox()
        self.lang_combo.addItems(["de", "en", "tr", "es"])
        settings_group.addWidget(QLabel("Sprache:"))
        settings_group.addWidget(self.lang_combo)
        layout.addLayout(settings_group)

        # Bereich 4: Log & Skriptauswahl
        self.log = QTextEdit()
        self.log.setReadOnly(True)
        self.log.setStyleSheet("background-color: #1e1e1e; color: #d4d4d4; font-family: Consolas;")
        layout.addWidget(self.log)

        self.script_selector = QComboBox()
        self.script_selector.addItems([
            "scripts/prepare_manuscript.py",
            "scripts/split_subchapters.py",
            "scripts/chunk_builder.py",
            "scripts/hoerbuch_generator.py",
            "scripts/sentence_chunker.py"
        ])
        layout.addWidget(self.script_selector)

        btn_run = QPushButton("Skript starten")
        btn_run.setStyleSheet("background-color: #28a745; color: white; height: 45px; font-weight: bold;")
        btn_run.clicked.connect(self.execute_script)
        layout.addWidget(btn_run)

    def select_input_file(self):
        path, _ = QFileDialog.getOpenFileName(self, "Quelldatei wählen")
        if path: self.input_path.setText(path)

    def select_input_dir(self):
        path = QFileDialog.getExistingDirectory(self, "Quellordner wählen")
        if path: self.input_path.setText(path)

    def select_output_dir(self):
        path = QFileDialog.getExistingDirectory(self, "Zielordner wählen")
        if path: self.output_path.setText(path)

    def execute_script(self):
        script = self.script_selector.currentText()
        args = []
        
        if self.input_path.text():
            args.extend(["--input", self.input_path.text()])
        if self.output_path.text():
            args.extend(["--output", self.output_path.text()])
        
        args.extend(["--count", str(self.chunk_count.value())])
        args.extend(["--lang", self.lang_combo.currentText()])

        full_cmd = ["python", script] + args
        self.log.append(f"<b>Starte:</b> {' '.join(full_cmd)}")

        try:
            process = subprocess.Popen(
                full_cmd, 
                stdout=subprocess.PIPE, 
                stderr=subprocess.STDOUT, 
                text=True, 
                encoding="utf-8", 
                errors="replace"
            )
            while True:
                line = process.stdout.readline()
                if not line: break
                self.log.append(line.strip())
                QApplication.processEvents()
            process.wait()
            self.log.append("--- Fertig ---\n")
        except Exception as e:
            self.log.append(f"SYSTEM-FEHLER: {str(e)}")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = PipelineUI()
    window.show()
    sys.exit(app.exec())