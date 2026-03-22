import streamlit as st
import os
import subprocess

BASE_DIR = "../data"

FOLDERS = {
    "Input": "input",
    "Chunks": "chunks",
    "Optimized": "optimized",
    "Audio": "audio"
}

SCRIPTS = {
    "Cleaner": "../scripts/cleaner.py",
    "Parser": "../scripts/parser.py",
    "Chunker": "../scripts/chunker.py",
    "TTS": "../scripts/tts.py",
    "Quality Check": "../scripts/quality.py"
}

st.set_page_config(layout="wide")
st.title("AI Hörbuch Pipeline")

# -----------------------------
# LEFT: SCRIPTS
# -----------------------------
st.sidebar.header("Pipeline")

for name, path in SCRIPTS.items():
    if st.sidebar.button(name):
        st.sidebar.write(f"Running: {name}")
        result = subprocess.run(["python", path], capture_output=True, text=True)
        st.sidebar.text(result.stdout)
        st.sidebar.text(result.stderr)

# -----------------------------
# MIDDLE: FILES
# -----------------------------
st.header("Dateien")

selected_folder = st.selectbox("Ordner wählen", list(FOLDERS.keys()))
folder_path = os.path.join(BASE_DIR, FOLDERS[selected_folder])

files = []
if os.path.exists(folder_path):
    files = os.listdir(folder_path)

selected_file = st.selectbox("Datei wählen", files)

# -----------------------------
# RIGHT: TEXT VIEWER
# -----------------------------
st.header("Datei Inhalt")

if selected_file:
    file_path = os.path.join(folder_path, selected_file)

    if selected_file.endswith(".txt"):
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()
        st.text_area("Text", content, height=400)
    else:
        st.write("Keine Vorschau verfügbar")