from flask import Flask, render_template, jsonify
import subprocess
import threading
from flask import request
import os
TARGET_FILES = os.environ.get("TARGET_FILES")
app = Flask(__name__)
import subprocess
import threading

log_buffer = []
current_process = None


def run_script(script_path, files=None):
    global log_buffer, current_process

    import os

    log_buffer = []

    env = os.environ.copy()

    if files:
        env["TARGET_FILES"] = ",".join(files)

    process = subprocess.Popen(
        ["python", script_path],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        env=env
    )

    current_process = process

    for line in process.stdout:
        log_buffer.append(line)


# =========================
# PIPELINE START
# =========================
def run_pipeline():
    global logs

    logs.append("===== PIPELINE START =====")

    try:
        proc = subprocess.Popen(
            ["python", "./scripts/veredler.py"],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True
        )

        for line in proc.stdout:
            logs.append(line.strip())

    except Exception as e:
        logs.append(f"ERROR: {e}")

    logs.append("===== PIPELINE END =====")


# =========================
# ROUTES
# =========================
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/start_pipeline", methods=["POST"])
def start_pipeline():
    global process

    thread = threading.Thread(target=run_pipeline)
    thread.start()

    return jsonify({"status": "started"})





# =========================
# MAIN
# =========================

@app.route("/manuscripts")
def list_manuscripts():
    import os

    base = "manuskript_input"   # NEUER ORDNER!
    if not os.path.exists(base):
        return []

    folders = [f for f in os.listdir(base) if os.path.isdir(os.path.join(base, f))]
    return folders

@app.route("/run_veredler", methods=["POST"])
def run_veredler():
    data = request.get_json()
    files = data.get("files", [])

    print("SELECTED FILES:", files)  # DEBUG

    threading.Thread(
        target=run_script,
        args=("scripts/veredler.py", files)
    ).start()

    return {"status": f"started {len(files)} files"}

@app.route("/files")
def list_files():
    import os
    folder = "subchapters_text"
    files = [f for f in os.listdir(folder) if f.endswith(".txt")]
    return files

@app.route("/run_tts_ready")
def run_tts_ready():
    threading.Thread(
        target=run_script,
        args=("scripts/build_tts_ready.py",)
    ).start()
    return {"status": "started tts_ready"}


@app.route("/logs")
def get_logs():
    return log_buffer
if __name__ == "__main__":
    print("===================================")
    print("AI Hörbuch Studio")
    print("http://localhost:5000")
    print("===================================")

    app.run(host="0.0.0.0", port=5000, debug=True)