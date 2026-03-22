from flask import Flask
app = Flask(__name__)

@app.route('/')
def home():
    return "TEST: Flask funktioniert!"

@app.route('/simple')
def simple():
    return "<h1>Einfacher Test</h1><p>Das sollte funktionieren.</p>"

if __name__ == '__main__':
    app.run(port=5001)