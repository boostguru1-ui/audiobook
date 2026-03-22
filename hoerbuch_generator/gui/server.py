import os
import json
from http.server import SimpleHTTPRequestHandler, HTTPServer
import urllib.parse
import subprocess

# Basispfade
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data"))
SCRIPTS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "scripts"))

PORT = 8000

class Handler(SimpleHTTPRequestHandler):

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        query = urllib.parse.parse_qs(parsed.query)

        if path == "/":
            self.send_html(self.render_home())

        elif path == "/view":
            file = query.get("file", [""])[0]
            self.send_html(self.render_file(file))

        elif path == "/run":
            script = query.get("script", [""])[0]
            output = self.run_script(script)
            self.send_html(self.render_output(output))

        elif path == "/quality":
            self.send_html(self.render_quality())

        else:
            self.send_error(404)

    def send_html(self, content):
        self.send_response(200)
        self.send_header("Content-type", "text/html")
        self.end_headers()
        self.wfile.write(content.encode("utf-8"))

    def render_home(self):
        files_html = ""

        for root, dirs, files in os.walk(BASE_DIR):
            for file in files:
                if file.endswith(".txt"):
                    full = os.path.join(root, file)
                    rel = os.path.relpath(full, BASE_DIR)
                    files_html += f'<li><a href="/view?file={rel}">{rel}</a></li>'

        scripts_html = ""
        for s in os.listdir(SCRIPTS_DIR):
            if s.endswith(".py"):
                scripts_html += f'<li><a href="/run?script={s}">▶ {s}</a></li>'

        return f"""
        <h1>AI Hörbuch Pipeline</h1>

        <a href="/quality">📊 Quality ansehen</a>
        <br><br>

        <h2>Dateien</h2>
        <ul>{files_html}</ul>

        <h2>Scripts</h2>
        <ul>{scripts_html}</ul>
        """

    def render_file(self, file):
        safe_path = os.path.join(BASE_DIR, file)

        if not os.path.exists(safe_path):
            return "<h1>Datei nicht gefunden</h1><a href='/'>Zurück</a>"

        with open(safe_path, "r", encoding="utf-8") as f:
            content = f.read()

        return f"""
        <h1>{file}</h1>
        <pre>{content}</pre>
        <br>
        <a href="/">Zurück</a>
        """

    def run_script(self, script):
        script_path = os.path.join(SCRIPTS_DIR, script)

        if not os.path.exists(script_path):
            return "Script nicht gefunden"

        result = subprocess.run(
            ["python", script_path],
            capture_output=True,
            text=True
        )

        return result.stdout + "\n" + result.stderr

    def render_output(self, output):
        return f"""
        <h1>Script Output</h1>
        <pre>{output}</pre>
        <br>
        <a href="/">Zurück</a>
        """

    def render_quality(self):
        path = os.path.join(BASE_DIR, "quality_results.json")

        if not os.path.exists(path):
            return "<h1>Keine Ergebnisse vorhanden</h1><a href='/'>Zurück</a>"

        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)

        rows = ""
        for item in data:
            color = "green" if item["status"] == "OK" else "red"
            rows += f"""
            <tr>
                <td>{item['file']}</td>
                <td>{item['wer']}</td>
                <td style='color:{color}'>{item['status']}</td>
            </tr>
            """

        return f"""
        <h1>Quality Ergebnisse</h1>

        <table border="1" cellpadding="5">
            <tr>
                <th>File</th>
                <th>WER</th>
                <th>Status</th>
            </tr>
            {rows}
        </table>

        <br>
        <a href="/">Zurück</a>
        """

if __name__ == "__main__":
    print(f"Server läuft auf http://localhost:{PORT}")
    HTTPServer(("0.0.0.0", PORT), Handler).serve_forever()