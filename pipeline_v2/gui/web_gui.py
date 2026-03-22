"""
========================================================
AI HÖRBUCH GUI - PIPELINE CONTROL
========================================================

Start:
python gui/web_gui.py
→ http://localhost:5000
========================================================
"""

from flask import Flask, render_template_string, jsonify
import subprocess
import threading

app = Flask(__name__)

# ========================================================
# GLOBAL STATE
# ========================================================

log_buffer = []
current_process = None
is_running = False


# ========================================================
# PIPELINE EXECUTION
# ========================================================

def run_pipeline():
    global log_buffer, current_process, is_running

    if is_running:
        return

    is_running = True
    log_buffer = []

    log_buffer.append("===== PIPELINE START =====\n")

    try:
        process = subprocess.Popen(
            ["python", "pipeline/run_pipeline.py"],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True
        )

        current_process = process

        for line in process.stdout:
            log_buffer.append(line)

        process.wait()

    except Exception as e:
        log_buffer.append(f"ERROR: {e}")

    log_buffer.append("\n===== PIPELINE END =====")
    is_running = False


# ========================================================
# ROUTES
# ========================================================

@app.route("/")
def index():
    return render_template_string("""
    <html>
    <head>
        <title>AI Hörbuch Pipeline</title>
    </head>
    <body style="font-family: monospace;">

        <h1>🎧 AI Hörbuch Pipeline</h1>

        <button onclick="startPipeline()">🚀 Pipeline starten</button>

        <h2>Status:</h2>
        <div id="status">Idle</div>

        <h2>Logs:</h2>
        <pre id="logs" style="background:#111;color:#0f0;padding:10px;height:500px;overflow:auto;"></pre>

        <script>
            function startPipeline() {
                fetch('/start')
                document.getElementById("status").innerText = "Running..."
            }

            function fetchLogs() {
                fetch('/logs')
                    .then(r => r.json())
                    .then(data => {
                        document.getElementById("logs").innerText = data.join("");
                    })
            }

            setInterval(fetchLogs, 1000)
        </script>

    </body>
    </html>
    """)


@app.route("/start")
def start():
    thread = threading.Thread(target=run_pipeline)
    thread.start()
    return jsonify({"status": "started"})


@app.route("/logs")
def logs():
    return jsonify(log_buffer)


# ========================================================
# MAIN
# ========================================================

if __name__ == "__main__":
    print("===================================")
    print("AI Hörbuch Studio")
    print("http://localhost:5000")
    print("===================================")

    app.run(host="0.0.0.0", port=5000, debug=True)