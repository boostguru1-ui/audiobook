# AUDIOBOOK PRODUCTION PIPELINE - VOLLSTÄNDIGE DOKUMENTATION

## 📋 ÜBERSICHT

Dieses System automatisiert die Produktion von Hörbüchern mit Qualitätskontrolle durch Speech-to-Text Vergleich.

## 🏗️ PROJEKTSTRUKTUR

```
audiobook_pipeline/
├── PHASE 0: INPUT
│   └── manuskript_input/          # Eingabe: .doc/.txt Dateien
│
├── PHASE 1: TEXT VORBEREITUNG
│   ├── translated_text/           # Übersetzte Texte
│   ├── scripts/prepare_manuscript.py
│   ├── scripts/translate_manuscript.py
│   └── scripts/clean_text_generic.py
│
├── PHASE 2: CHUNK AUFTEILUNG
│   ├── chunks_text/               # Text-Chunks
│   ├── chunks_master/             # Master-Chunks
│   ├── chunks_clean/              # Bereinigte Chunks
│   ├── scripts/chunk_builder.py   # Chunk-Splitter
│   └── scripts/build_chunks_from_csv.py
│
├── PHASE 3: TTS VORBEREITUNG
│   ├── tts_ready_chunks/          # TTS-bereite Chunks
│   └── scripts/format_tts_chunks.py
│
├── PHASE 4: AUDIO PRODUKTION
│   ├── audio_chunks/              # Audio-Chunks
│   ├── chapters_audio/            # Kapitel-Audio
│   ├── final_audiobook/           # Finales Hörbuch
│   └── scripts/hoerbuch_generator.py
│
├── PHASE 5: QUALITÄTSKONTROLLE
│   ├── whisper_test_output.csv    # STT-Tests
│   ├── rerender_chunks/           # Schlechte Audios
│   ├── rerender_queue/            # Re-Render Queue
│   ├── scripts/translation_qc.py  # Quality Check
│   └── scripts/build_chunks_and_rerender.py
│
├── PHASE 6: ITERATIVE VERBESSERUNG
│   └── (Wiederhole Phase 2-5 bis Qualität passt)
│
└── KONTROLLE & LOGGING
    ├── pipeline_ui.py             # Haupt-GUI
    ├── logs/                      # Log-Dateien
    └── scripts/show_columns.py    # Debugging
```

## 🚀 SCHNELLSTART

### 1. Vorbereitung
```bash
# In das Projektverzeichnis wechseln
cd D:/Programming/audiobook_pipeline

# GUI starten
python pipeline_ui.py
```

### 2. Grundlegender Workflow
1. **Manuskript** in `manuskript_input/` ablegen
2. **GUI starten** und Pipeline ausführen
3. **Qualität prüfen** mit STT-Vergleich
4. **Schlechte Passagen** neu rendern

## 📊 DETAILLIERTE DOKUMENTATION

### 1. chunk_builder.py - CHUNK AUFTEILUNG
```python
# Teilt Text in Chunks für TTS
# Konfiguration:
INPUT_FILE = "../translated_text/book_de.txt"  # Eingabetext
OUTPUT_DIR = "../chunks_text"                 # Ausgabeverzeichnis
MAX_LINES = 3                                 # Zeilen pro Chunk

# Features:
# - Teilt Text in gleichmäßige Chunks
# - Erstellt nummerierte .txt Dateien
# - Einfache Konfiguration

# Limitationen (laut Ihrem Workflow):
# - Keine Satz-basierte Aufteilung
# - Keine Kapitel-Erkennung
# - Keine Struktur-Extraktion
```

### 2. format_tts_chunks.py - TTS VORBEREITUNG
```python
# Bereitet Chunks für Text-to-Speech vor
# Wahrscheinliche Funktionen:
# - Satzzeichen korrigieren
# - Formatierung für TTS optimieren
# - Spezielle Zeichen behandeln
```

### 3. hoerbuch_generator.py - AUDIO RENDERING
```python
# Haupt-Rendering Skript
# Erstellt Audio aus Text-Chunks
# Integration mit TTS-Engine (z.B. ElevenLabs, Google TTS)
```

### 4. translation_qc.py - QUALITÄTSKONTROLLE
```python
# Quality Check nach STT (Speech-to-Text)
# Vergleicht:
# 1. Original Text (TTS Input)
# 2. STT Output (Whisper/andere)
# 3. Berechnet Qualitäts-Score
```

### 5. build_chunks_and_rerender.py - ITERATIVE VERBESSERUNG
```python
# Automatisiertes Re-Rendering
# Für:
# - Schlechte Quality Scores
# - Manuell markierte Passagen
# - Iterative Verbesserung
```

## 🔄 KOMPLETTER WORKFLOW (Ihre Beschreibung)

### PHASE 1: CHUNK-AUFTEILUNG
1. **Input:** Buch als .doc/.docx in `manuskript_input/`
2. **Chunk-Größe:** Aktuell: 3 Zeilen (fest) → FEHLEND: 1-5 Sätze wählbar
3. **Kapitel/Unterkapitel:** FEHLEND: Eigene Chunks
4. **Struktur:** FEHLEND: Extra Datei für Kapitel/Überschriften

### PHASE 2: TEXT-VORBEREITUNG
5. **Formatierung:** ✅ `format_tts_chunks.py`
6. **Quality Check:** ✅ `translation_qc.py` (basic)

### PHASE 3: RENDERING & QUALITÄTSKONTROLLE
7. **TTS Rendering:** ✅ `hoerbuch_generator.py`
8. **Speech-to-Text:** ✅ `whisper_test_output.csv` zeigt STT
9. **Score-System:** 🔧 Teilweise in `translation_qc.py`
10. **Vergleich:** 🔧 STT-TTS Auto-Vergleich fehlt
11. **Fehler-Isolation:** ✅ `rerender_chunks/` Ordner

### PHASE 4: ITERATIVE VERBESSERUNG
12. **Schlechte Texte:** ✅ Manuelle/automatische Identifikation
13. **Neu formatieren:** ✅ `clean_text_*.py` Skripte
14. **Neu aufnehmen:** ✅ `rerender_queue/` System
15. **Nochmal STT:** 🔧 Automatischer STT nach Re-Render fehlt
16. **Wiederholen:** 🔧 Vollautomatische Schleife fehlt

## 🎯 FEHLENDE FEATURES (Ihr Workflow vs. Aktuell)

### HOHE PRIORITÄT:
1. **Intelligente Chunk-Aufteilung** mit Satz-basierter Auswahl (1-5)
2. **Kapitel/Struktur-Erkennung** und separate Speicherung
3. **Automatisches Scoring-System** mit Kategorien (verständlich/perfekt/ungenügend)
4. **STT-TTS Auto-Vergleich** mit Diff-Analyse

### MITTLERE PRIORITÄT:
5. **Vollautomatische iterative Verbesserung**
6. **GUI-Integration** aller Features
7. **Progress-Tracking** für lange Prozesse

### NIEDRIGE PRIORITÄT:
8. **Multi-Language Support** erweitern
9. **Cloud-Integration** für Skalierung
10. **API-Schnittstellen** für externe Tools

## 🛠️ VORHANDENE SKRIPTE IM DETAIL

### scripts/ Verzeichnis:
- `chunk_builder.py` - Grundlegende Chunk-Aufteilung
- `build_chunks_from_csv.py` - Alternative CSV-basierte Aufteilung
- `format_tts_chunks.py` - TTS-Formatierung
- `hoerbuch_generator.py` - Audio-Rendering
- `prepare_manuscript.py` - Manuskript-Vorbereitung
- `translate_manuscript.py` - Übersetzung
- `clean_text_generic.py` - Textbereinigung
- `clean_sanskrit_text.py` - Spezielle Sanskrit-Bereinigung
- `translation_qc.py` - Quality Check
- `build_chunks_and_rerender.py` - Re-Rendering
- `show_columns.py` - Debugging/Daten-Inspektion

## 📈 QUALITÄTSMETRIKEN

### Aktuell verfügbar:
- **STT Accuracy** (via Whisper Tests)
- **Manuelle Bewertung** (durch `translation_qc.py`)
- **Re-Render Rate** (über `rerender_chunks/`)

### Gewünscht (laut Workflow):
- **Verständlichkeits-Score** (1-10)
- **Perfekt/OK/Ungenügend** Kategorien
- **Automatische Fehler-Erkennung**
- **Progressiver Verbesserungs-Tracking**

## 🔧 INSTALLATION & ABHÄNGIGKEITEN

### Vermutete Abhängigkeiten:
```bash
# TTS Engine (z.B. ElevenLabs, Google TTS)
pip install elevenlabs google-cloud-texttospeech

# Speech-to-Text (Whisper)
pip install openai-whisper

# Text Processing
pip install pandas numpy
pip install python-docx  # Für .docx Dateien

# GUI
pip install customtkinter
```

### Konfiguration:
- **API Keys** für TTS/STT Services
- **Pfade** in Skripten anpassen
- **Quality Thresholds** einstellen

## 🚨 FEHLERBEHEBUNG

### Häufige Probleme:
1. **API Limits** bei TTS/STT Services
2. **Speicherprobleme** bei großen Büchern
3. **Encoding Issues** mit Sonderzeichen
4. **Netzwerk-Probleme** bei Cloud-Services

### Lösungen:
- **Chunk-Größe reduzieren**
- **Local TTS/STT** verwenden
- **Encoding auf UTF-8** stellen
- **Retry-Mechanismen** implementieren

## 📞 SUPPORT

### Bei Problemen:
1. **Logs prüfen:** `logs/` Verzeichnis
2. **GUI verwenden:** `pipeline_ui.py`
3. **Skripte testen:** Einzeln ausführen
4. **Konfiguration prüfen:** Pfade und API Keys

### Debugging:
```bash
# Einzelne Skripte testen
python scripts/chunk_builder.py
python scripts/translation_qc.py

# Logs anzeigen
Get-Content logs/latest.log -Tail 100
```

## 🔮 ZUKUNFTSENTWICKLUNG

### Geplante Erweiterungen:
1. **AI-basierte Quality Prediction**
2. **Multi-Voice Support** für Charaktere
3. **Emotion Detection** für passende Betonung
4. **Automatische Kapitel-Markierung**
5. **Podcast-Export** für verschiedene Plattformen

### Integrationen:
- **Spotify/Apple Podcasts** Export
- **YouTube** mit Untertiteln
- **Audiobook Platforms** (Audible, etc.)
- **E-Learning** Systeme

## ✅ ZUSAMMENFASSUNG

### Sie haben bereits:
- ✅ Komplette Pipeline-Struktur
- ✅ Grundlegende Chunk-Aufteilung
- ✅ TTS-Rendering
- ✅ STT-Quality Check
- ✅ Re-Render System
- ✅ GUI für Steuerung

### Zu implementieren (Ihr Workflow):
- 🔧 Intelligente Satz-basierte Chunk-Aufteilung
- 🔧 Kapitel/Struktur-Erkennung
- 🔧 Automatisches Scoring-System
- 🔧 STT-TTS Auto-Vergleich
- 🔧 Vollautomatische iterative Verbesserung

## 🏁 NÄCHSTE SCHRITTE

1. **GUI erweitern** für neue Features
2. **Intelligenten Chunker** implementieren
3. **Scoring-System** entwickeln
4. **Auto-Vergleich** integrieren
5. **Dokumentation aktualisieren**

---

*Dokumentation erstellt am 2026-03-07*
*System Version: 1.0*
*Letzte Aktualisierung der Dokumentation: 2026-03-07 10:15:00*