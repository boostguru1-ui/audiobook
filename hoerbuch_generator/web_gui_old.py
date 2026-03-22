#!/usr/bin/env python3
"""
AI Hörbuch Studio - Web GUI
Webbasierte Oberfläche für den Hörbuch Generator
"""

import os
import json
import subprocess
import sys
from datetime import datetime
from flask import render_template  # Ändern von render_template_string

@app.route('/')
def index():
    return render_template('index.html', output_dir=OUTPUT_FOLDER)
app = Flask(__name__)

# Konfiguration
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
OUTPUT_FOLDER = os.path.join(BASE_DIR, 'output_audio')

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# HTML Template
HTML_TEMPLATE = '''
<!OCTYPE html>
<html lang="de">
<head>D
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AI Hörbuch Studio</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
            min-height: 100vh;
            color: #fff;
            padding: 20px;
        }

        .container {
            max-width: 900px;
            margin: 0 auto;
        }

        h1 {
            text-align: center;
            margin-bottom: 30px;
            font-size: 2.5em;
            background: linear-gradient(45deg, #00d4ff, #7b2cbf);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }

        .card {
            background: rgba(255, 255, 255, 0.05);
            border-radius: 16px;
            padding: 25px;
            margin-bottom: 20px;
            border: 1px solid rgba(255, 255, 255, 0.1);
            backdrop-filter: blur(10px);# HTML Template
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="de">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AI Hörbuch Studio</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
            min-height: 100vh;
            color: #fff;
            padding: 20px;
        }

        .container {
            max-width: 900px;
            margin: 0 auto;
        }

        h1 {
            text-align: center;
            margin-bottom: 30px;
            font-size: 2.5em;
            background: linear-gradient(45deg, #00d4ff, #7b2cbf);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }

        .card {
            background: rgba(255, 255, 255, 0.05);
            border-radius: 16px;
            padding: 25px;
            margin-bottom: 20px;
            border: 1px solid rgba(255, 255, 255, 0.1);
            backdrop-filter: blur(10px);
        }

        .card-title {
            font-size: 1.2em;
            margin-bottom: 20px;
            color: #00d4ff;
            display: flex;
            align-items: center;
            gap: 10px;
        }

        .form-group {
            margin-bottom: 15px;
        }

        label {
            display: block;
            margin-bottom: 8px;
            color: #aaa;
            font-size: 0.9em;
        }

        input[type="text"], input[type="number"], select {
            width: 100%;
            padding: 12px 15px;
            border: 1px solid rgba(255, 255, 255, 0.2);
            border-radius: 8px;
            background: rgba(0, 0, 0, 0.3);
            color: #fff;
            font-size: 1em;
            transition: all 0.3s;
        }

        input[type="text"]:focus, input[type="number"]:focus, select:focus {
            outline: none;
            border-color: #00d4ff;
            box-shadow: 0 0 0 3px rgba(0, 212, 255, 0.2);
        }

        .input-row {
            display: flex;
            gap: 10px;
        }

        .input-row input {
            flex: 1;
        }

        button {
            padding: 12px 24px;
            border: none;
            border-radius: 8px;
            cursor: pointer;
            font-size: 0.95em;
            transition: all 0.3s;
            font-weight: 500;
        }

        .btn-secondary {
            background: rgba(255, 255, 255, 0.1);
            color: #fff;
        }

        .btn-secondary:hover {
            background: rgba(255, 255, 255, 0.2);
        }

        .btn-primary {
            background: linear-gradient(45deg, #28a745, #20c997);
            color: #fff;
            font-size: 1.2em;
            font-weight: bold;
            padding: 18px 40px;
            width: 100%;
            margin-top: 20px;
        }

        .btn-primary:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 30px rgba(40, 167, 69, 0.3);
        }

        .btn-primary:disabled {
            background: #666;
            cursor: not-allowed;
            transform: none;
            box-shadow: none;
        }

        .file-list {
            max-height: 300px;
            overflow-y: auto;
            background: rgba(0, 0, 0, 0.2);
            border-radius: 8px;
            padding: 15px;
        }

        .file-item {
            display: flex;
            align-items: center;
            padding: 10px;
            border-bottom: 1px solid rgba(255, 255, 255, 0.05);
            transition: background 0.2s;
        }

        .file-item:hover {
            background: rgba(255, 255, 255, 0.05);
        }

        .file-item:last-child {
            border-bottom: none;
        }

        .file-item input[type="checkbox"] {
            width: 20px;
            height: 20px;
            margin-right: 12px;
            cursor: pointer;
            accent-color: #00d4ff;
        }

        .file-item label {
            margin: 0;
            cursor: pointer;
            flex: 1;
            color: #fff;
        }

        .file-item .file-size {
            color: #888;
            font-size: 0.85em;
        }

        .slider-container {
            display: flex;
            align-items: center;
            gap: 15px;
        }

        input[type="range"] {
            flex: 1;
            -webkit-appearance: none;
            height: 8px;
            border-radius: 4px;
            background: rgba(255, 255, 255, 0.2);
            outline: none;
        }

        input[type="range"]::-webkit-slider-thumb {
            -webkit-appearance: none;
            width: 24px;
            height: 24px;
            border-radius: 50%;
            background: #00d4ff;
            cursor: pointer;
            box-shadow: 0 0 10px rgba(0, 212, 255, 0.5);
        }

        .slider-value {
            min-width: 50px;
            text-align: center;
            font-weight: bold;
            color: #00d4ff;
        }

        .status-bar {
            position: fixed;
            bottom: 0;
            left: 0;
            right: 0;
            background: rgba(0, 0, 0, 0.9);
            padding: 15px;
            text-align: center;
            border-top: 1px solid rgba(255, 255, 255, 0.1);
        }

        .status-bar.success {
            background: rgba(40, 167, 69, 0.9);
        }

        .status-bar.error {
            background: rgba(220, 53, 69, 0.9);
        }

        .status-bar.processing {
            background: rgba(0, 123, 255, 0.9);
        }

        .empty-state {
            text-align: center;
            padding: 40px;
            color: #888;
        }

        .empty-state svg {
            width: 64px;
            height: 64px;
            margin-bottom: 15px;
            opacity: 0.5;
        }

        .select-all {
            margin-bottom: 15px;
            padding-bottom: 15px;
            border-bottom: 1px solid rgba(255, 255, 255, 0.1);
        }

        .progress-bar {
            width: 100%;
            height: 30px;
            background: rgba(0, 0, 0, 0.3);
            border-radius: 15px;
            overflow: hidden;
            margin-top: 20px;
            display: none;
        }

        .progress-bar.active {
            display: block;
        }

        .progress-fill {
            height: 100%;
            background: linear-gradient(45deg, #28a745, #20c997);
            width: 0%;
            transition: width 0.3s;
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: bold;
            font-size: 0.9em;
        }

        .output-files {
            margin-top: 20px;
        }

        .output-file {
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 12px;
            background: rgba(40, 167, 69, 0.1);
            border: 1px solid rgba(40, 167, 69, 0.3);
            border-radius: 8px;
            margin-bottom: 10px;
        }

        .output-file a {
            color: #28a745;
            text-decoration: none;
        }

        .output-file a:hover {
            text-decoration: underline;
        }

        .icon {
            font-size: 1.2em;
        }

        .hidden {
            display: none !important;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🎧 AI Hörbuch Studio</h1>

        <!-- Pfade -->
        <div class="card">
            <div class="card-title">
                <span class="icon">📂</span>
                Pfade & Quellen
            </div>

            <div class="form-group">
                <label>Text-Chunks Ordner (mit .txt Dateien):</label>
                <div class="input-row">
                    <input type="text" id="inputDir" placeholder="/pfad/zu/chunks" value="{{ input_dir }}">
                    <button class="btn-secondary" onclick="scanFiles()">📁 Scannen</button>
                </div>
            </div>

            <div class="form-group">
                <label>Ausgabe Ordner (für .wav Dateien):</label>
                <div class="input-row">
                    <input type="text" id="outputDir" value="{{ output_dir }}">
                    <button class="btn-secondary" onclick="selectOutputDir()">📁 Wählen</button>
                </div>
            </div>

            <div class="form-group">
                <label>Referenz Audio (optional):</label>
                <div class="input-row">
                    <input type="text" id="refAudio" placeholder="ref_audio.wav">
                    <button class="btn-secondary" onclick="selectRefAudio()">📁 Wählen</button>
                </div>
            </div>
        </div>

        <!-- Datei-Liste -->
        <div class="card">
            <div class="card-title">
                <span class="icon">📄</span>
                Verfügbare Dateien
                <span id="fileCount" style="margin-left: auto; color: #888; font-size: 0.8em;"></span>
            </div>

            <div class="select-all">
                <label style="display: flex; align-items: center; cursor: pointer;">
                    <input type="checkbox" id="selectAll" onchange="toggleAll()" checked>
                    <span style="margin-left: 10px;">Alle auswählen</span>
                </label>
            </div>

            <div class="file-list" id="fileList">
                <div class="empty-state">
                    <div style="font-size: 3em; margin-bottom: 10px;">📂</div>
                    <p>Wähle einen Ordner mit .txt Dateien</p>
                </div>
            </div>
        </div>

        <!-- Audio Parameter -->
        <div class="card">
            <div class="card-title">
                <span class="icon">🎚️</span>
                Audio-Parameter
            </div>

            <div class="form-group">
                <label>Sprechegeschwindigkeit (Tempo):</label>
                <div class="slider-container">
                    <span>0.7x</span>
                    <input type="range" id="speedSlider" min="0.7" max="1.4" step="0.1" value="1.0" oninput="updateSpeed(this.value)">
                    <span>1.4x</span>
                    <div class="slider-value" id="speedValue">1.0x</div>
                </div>
            </div>
        </div>

        <!-- Start Button -->
        <button class="btn-primary" id="startBtn" onclick="startRendering()">
            🚀 RENDERN STARTEN
        </button>

        <!-- Fortschritt -->
        <div class="progress-bar" id="progressBar">
            <div class="progress-fill" id="progressFill">0%</div>
        </div>

        <!-- Output Dateien -->
        <div class="output-files hidden" id="outputFiles">
            <div class="card">
                <div class="card-title">
                    <span class="icon">✅</span>
                    Erzeugte Dateien
                </div>
                <div id="outputList"></div>
            </div>
        </div>
    </div>

    <!-- Status Bar -->
    <div class="status-bar" id="statusBar" style="display: none;"></div>

    <script>
        let files = [];
        let isProcessing = false;

        function updateSpeed(value) {
            document.getElementById('speedValue').textContent = value + 'x';
        }

        function toggleAll() {
            const selectAll = document.getElementById('selectAll').checked;
            document.querySelectorAll('.file-checkbox').forEach(cb => {
                cb.checked = selectAll;
            });
        }

        function showStatus(message, type = 'info') {
            const bar = document.getElementById('statusBar');
            bar.textContent = message;
            bar.className = 'status-bar ' + type;
            bar.style.display = 'block';

            if (type !== 'processing') {
                setTimeout(() => {
                    bar.style.display = 'none';
                }, 5000);
            }
        }

        async function scanFiles() {
            const inputDir = document.getElementById('inputDir').value;
            if (!inputDir) {
                showStatus('Bitte gib einen Ordnerpfad ein', 'error');
                return;
            }

            try {
                const response = await fetch('/api/scan', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({directory: inputDir})
                });

                const data = await response.json();

                if (data.error) {
                    showStatus(data.error, 'error');
                    return;
                }

                files = data.files || [];
                renderFileList();
                showStatus(`${files.length} Dateien gefunden`, 'success');
            } catch (err) {
                showStatus('Fehler beim Scannen: ' + err.message, 'error');
            }
        }

        function renderFileList() {
            const container = document.getElementById('fileList');
            const countEl = document.getElementById('fileCount');

            if (files.length === 0) {
                container.innerHTML = `
                    <div class="empty-state">
                        <div style="font-size: 3em; margin-bottom: 10px;">📂</div>
                        <p>Keine .txt Dateien gefunden</p>
                    </div>
                `;
                countEl.textContent = '';
                return;
            }

            countEl.textContent = `${files.length} Dateien`;

            let html = '';
            files.forEach((file, index) => {
                html += `
                    <div class="file-item">
                        <input type="checkbox" class="file-checkbox" id="file${index}" value="${file.name}" checked>
                        <label for="file${index}">${file.name}</label>
                        <span class="file-size">${file.size}</span>
                    </div>
                `;
            });

            container.innerHTML = html;
        }

        function selectOutputDir() {
            // Im Browser können wir keinen nativen Datei-Dialog öffnen
            // Der Benutzer muss den Pfad manuell eingeben
            showStatus('Bitte gib den Ausgabe-Pfad manuell ein', 'info');
        }

        function selectRefAudio() {
            showStatus('Bitte gib den Pfad zur Referenz-Audio manuell ein', 'info');
        }

        async function startRendering() {
            if (isProcessing) return;

            const selectedFiles = [];
            document.querySelectorAll('.file-checkbox:checked').forEach(cb => {
                selectedFiles.push(cb.value);
            });

            if (selectedFiles.length === 0) {
                showStatus('Bitte wähle mindestens eine Datei aus', 'error');
                return;
            }

            const inputDir = document.getElementById('inputDir').value;
            const outputDir = document.getElementById('outputDir').value;
            const refAudio = document.getElementById('refAudio').value;
            const speed = document.getElementById('speedSlider').value;

            isProcessing = true;
            document.getElementById('startBtn').disabled = true;
            document.getElementById('startBtn').textContent = '⏳ VERARBEITUNG LÄUFT...';

            const progressBar = document.getElementById('progressBar');
            const progressFill = document.getElementById('progressFill');
            progressBar.classList.add('active');

            showStatus('Rendering gestartet...', 'processing');

            try {
                const response = await fetch('/api/render', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({
                        files: selectedFiles,
                        input_dir: inputDir,
                        output_dir: outputDir,
                        ref_audio: refAudio,
                        speed: parseFloat(speed)
                    })
                });

                const data = await response.json();

                if (data.error) {
                    showStatus(data.error, 'error');
                } else {
                    progressFill.style.width = '100%';
                    progressFill.textContent = '100%';
                    showStatus(`✅ ${data.processed} Dateien verarbeitet`, 'success');
                    showOutputFiles(data.output_files || []);
                }
            } catch (err) {
                showStatus('Fehler: ' + err.message, 'error');
            } finally {
                isProcessing = false;
                document.getElementById('startBtn').disabled = false;
                document.getElementById('startBtn').textContent = '🚀 RENDERN STARTEN';
                progressBar.classList.remove('active');
                progressFill.style.width = '0%';
                progressFill.textContent = '0%';
            }
        }

        function showOutputFiles(outputFiles) {
            const container = document.getElementById('outputFiles');
            const list = document.getElementById('outputList');

            if (outputFiles.length === 0) {
                container.classList.add('hidden');
                return;
            }

            let html = '';
            outputFiles.forEach(file => {
                html += `
                    <div class="output-file">
                        <span>🎵 ${file.name}</span>
                        <a href="/download/${file.name}" download>⬇️ Download</a>
                    </div>
                `;
            });

            list.innerHTML = html;
            container.classList.remove('hidden');
        }

        // Initial scan if directory is set
        window.onload = function() {
            const inputDir = document.getElementById('inputDir').value;
            if (inputDir) {
                scanFiles();
            }
        };
    </script>
</body>
</html>
'''


# The provided code is identical to the suggested edit. No changes are required.


@app.route('/api/scan', methods=['POST'])
def scan_directory():
    """Scannt einen Ordner nach .txt Dateien"""
    data = request.json
    directory = data.get('directory', '')

    if not directory or not os.path.exists(directory):
        return jsonify({'error': 'Ordner nicht gefunden'}), 400

    files = []
    try:
        for filename in sorted(os.listdir(directory)):
            if filename.endswith('.txt'):
                filepath = os.path.join(directory, filename)
                size = os.path.getsize(filepath)
                size_str = f"{size} B" if size < 1024 else f"{size/1024:.1f} KB"
                files.append({
                    'name': filename,
                    'size': size_str,
                    'path': filepath
                })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

    return jsonify({'files': files})


@app.route('/api/render', methods=['POST'])
def render_audio():
    """Startet das Rendering der ausgewählten Dateien"""
    data = request.json
    files = data.get('files', [])
    input_dir = data.get('input_dir', '')
    output_dir = data.get('output_dir', OUTPUT_FOLDER)
    ref_audio = data.get('ref_audio', '')
    speed = data.get('speed', 1.0)

    if not files:
        return jsonify({'error': 'Keine Dateien ausgewählt'}), 400

    if not os.path.exists(input_dir):
        return jsonify({'error': 'Eingabe-Ordner nicht gefunden'}), 400

    # Erstelle Ausgabe-Ordner falls nötig
    os.makedirs(output_dir, exist_ok=True)

    output_files = []
    processed = 0

    try:
        # Versuche den echten Generator zu importieren
        try:
            sys.path.insert(0, BASE_DIR)
            from hoerbuch_generator import Qwen3TTSModel, generate_audio_for_chunk
            has_real_logic = True
        except ImportError:
            has_real_logic = False

        for filename in files:
            input_path = os.path.join(input_dir, filename)
            output_name = filename.replace('.txt', '.wav')
            output_path = os.path.join(output_dir, output_name)

            if has_real_logic:
                # Echte Verarbeitung
                try:
                    generate_audio_for_chunk(input_path, output_path, ref_audio, speed)
                    output_files.append({'name': output_name, 'path': output_path})
                    processed += 1
                except Exception as e:
                    print(f"Fehler bei {filename}: {e}")
            else:
                # Dummy-Verarbeitung (für Test)
                # Erstelle eine leere Datei als Platzhalter
                with open(output_path, 'w') as f:
                    f.write(f"# Platzhalter für {filename}\\n")
                    f.write(f"# Speed: {speed}x\\n")
                    f.write(f"# Ref: {ref_audio}\\n")
                output_files.append({'name': output_name, 'path': output_path})
                processed += 1

        return jsonify({
            'success': True,
            'processed': processed,
            'output_files': output_files
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/download/<filename>')
def download_file(filename):
    """Download einer erzeugten Datei"""
    return send_from_directory(OUTPUT_FOLDER, filename, as_attachment=True)


# ============================================
# DEBUG: NEUE index() Funktion
# ============================================
@app.route('/')
def index():
    """Hauptseite - Debug Version"""
    
    print("=" * 60)
    print("DEBUG: index() Funktion wird aufgerufen!")
    print(f"HTML Template Länge: {len(HTML_TEMPLATE)} Zeichen")
    
    # Template-Info sammeln
    template_length = len(HTML_TEMPLATE)
    template_start = repr(HTML_TEMPLATE[:50]) if HTML_TEMPLATE else "LEER"
    template_end = repr(HTML_TEMPLATE[-50:]) if HTML_TEMPLATE else "LEER"
    has_html = "✅" if HTML_TEMPLATE and '</html>' in HTML_TEMPLATE else "❌"
    has_body = "✅" if HTML_TEMPLATE and '</body>' in HTML_TEMPLATE else "❌"
    
    # Einfache Test-Seite (OHNE f-string, mit format())
    test_html = '''<!DOCTYPE html>
<html>
<head>
    <title>🎧 AI Hörbuch Studio - DEBUG</title>
    <style>
        body {{ font-family: Arial; margin: 40px; }}
        h1 {{ color: #4CAF50; }}
        .debug {{ background: #f0f0f0; padding: 20px; margin: 20px 0; }}
    </style>
</head>
<body>
    <h1>✅ DEBUG: Flask funktioniert!</h1>
    <p>Die index() Funktion wurde erfolgreich aufgerufen.</p>
    
    <div class="debug">
        <h3>Debug-Info:</h3>
        <p><strong>Template Länge:</strong> {length} Zeichen</p>
        <p><strong>Template Anfang:</strong> {start}</p>
        <p><strong>Template Ende:</strong> {end}</p>
        <p><strong>Hat &lt;/html&gt; Tag:</strong> {has_html}</p>
        <p><strong>Hat &lt;/body&gt; Tag:</strong> {has_body}</p>
    </div>
    
    <p><a href="/test">Test-Route</a> | <a href="/api/scan">API Test</a></p>
</body>
</html>'''.format(
        length=template_length,
        start=template_start,
        end=template_end,
        has_html=has_html,
        has_body=has_body
    )
    
    return test_html

# Test-Route
@app.route('/test')
def test():
    return "<h1>Test-Route funktioniert!</h1><p>Alles OK.</p>"
# ============================================

if __name__ == '__main__':
    print("=" * 60)
    print("🎧 AI Hörbuch Studio - Web GUI")
    print("=" * 60)
    print(f"🌐 URL: http://localhost:5000")
    print(f"🌐 Oder: http://<server-ip>:5000")
    print("=" * 60)
    print("Drücke Ctrl+C zum Beenden")
    print("=" * 60)

    # Starte den Server
    app.run(host='0.0.0.0', port=5000, debug=True)
