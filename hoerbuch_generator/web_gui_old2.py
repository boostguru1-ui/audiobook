from flask import Flask, render_template, send_from_directory
import os

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

TEMPLATE_DIR = os.path.join(BASE_DIR, "templates")
STATIC_DIR = os.path.join(BASE_DIR, "static")
JS_DIR = os.path.join(STATIC_DIR, "js")

app.template_folder = TEMPLATE_DIR
app.static_folder = STATIC_DIR


def ensure_folders():
    os.makedirs(TEMPLATE_DIR, exist_ok=True)
    os.makedirs(JS_DIR, exist_ok=True)


def create_html():
    html_file = os.path.join(TEMPLATE_DIR, "index.html")

    if os.path.exists(html_file):
        print("HTML existiert bereits")
        return

    html = """<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="UTF-8">
<title>AI Hörbuch Studio</title>
<style>

body{
font-family: Arial;
background:#f4f4f4;
padding:40px;
}

.container{
background:white;
padding:30px;
border-radius:10px;
max-width:900px;
margin:auto;
}

h1{
color:#333;
}

button{
padding:10px 20px;
font-size:16px;
}

</style>
</head>

<body>

<div class="container">

<h1>AI Hörbuch Studio</h1>

<p>Server läuft erfolgreich.</p>

<button onclick="test()">Test Button</button>

</div>

<script src="{{ url_for('static', filename='js/script.js') }}"></script>

</body>
</html>
"""

    with open(html_file, "w", encoding="utf-8") as f:
        f.write(html)

    print("HTML erstellt")


def create_js():
    js_file = os.path.join(JS_DIR, "script.js")

    if os.path.exists(js_file):
        print("JS existiert bereits")
        return

    js = """
function test(){
alert("JavaScript funktioniert!");
}
"""

    with open(js_file, "w", encoding="utf-8") as f:
        f.write(js)

    print("JS erstellt")


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/test")
def test():
    return "Server funktioniert"


if __name__ == "__main__":

    ensure_folders()

    create_html()

    create_js()

    print("Server startet...")

    app.run(debug=True)