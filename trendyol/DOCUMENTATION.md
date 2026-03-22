# PRODUKT-PIPELINE SYSTEM - VOLLSTÄNDIGE DOKUMENTATION

## 📋 ÜBERSICHT

Dieses System automatisiert die Verarbeitung von Produktdaten von PDF bis zu Marktplatz-Upload.

## 📁 DATEISTRUKTUR

```
trendyol/
├── KERN-SKRIPTE/
│   ├── run_pipeline.py          # Haupt-Pipeline
│   ├── config.py               # Konfiguration
│   ├── pdf_extractor.py        # PDF-Extraktion
│   ├── web_data_enricher.py    # Web-Scraping
│   └── marketplace_uploader.py # API-Upload
├── HILFS-SKRIPTE/
│   ├── test_system.py          # Systemtest
│   ├── pipeline_gui.py         # Grafische Oberfläche
│   ├── test_trendyol_api.py    # API-Test
│   └── upload_example_product.py # Beispiel-Upload
├── EXPORTE/
│   ├── output/                 # JSON Dateien
│   ├── exports/                # Excel/CSV Dateien
│   └── produkt_bilder/         # Extrahiere Bilder
└── KONFIGURATION/
    ├── Api Key.txt            # API Keys
    └── requirements.txt       # Python Abhängigkeiten
```

## 🚀 SCHNELLSTART

### 1. Installation
```bash
# Python Pakete installieren
pip install -r requirements.txt

# Playwright Browser installieren
python -m playwright install chromium
```

### 2. Konfiguration
Bearbeiten Sie `Api Key.txt`:
```
Trendyol Seller ID: 1151288
Trendyol API Key: 8U4j0T0sApYRzEujrWBe
Trendyol API Secret: Ewpp9UgsKkKd0MOvcVdy
```

### 3. System testen
```bash
python test_system.py
```

### 4. Pipeline ausführen
```bash
# Ohne Upload (nur Extraktion)
python run_pipeline.py --no-upload

# Mit Upload (zu Trendyol)
python run_pipeline.py
```

## 📊 DETAILLIERTE DOKUMENTATION

### 1. run_pipeline.py - HAUPT-PIPELINE
```python
# Haupt-Pipeline für Produkt-Datenverarbeitung
# Extrahiert Produkte aus PDF, holt Web-Daten, bereitet für Marktplätze vor

# PHASEN:
# 1. PDF-Extraktion: Liest Produkte aus PDF
# 2. Web-Enrichment: Holt Preise, Bilder, Beschreibungen
# 3. Bereinigung: Entfernt leere Werte, setzt Standardwerte
# 4. Upload: Lädt zu Trendyol/Hepsiburada hoch

# NUTZUNG:
python run_pipeline.py                    # Komplett mit Upload
python run_pipeline.py --no-upload        # Nur Extraktion
python run_pipeline.py --pdf pfad/zur/datei.pdf  # Spezifische PDF
```

### 2. config.py - KONFIGURATION
```python
# Zentrale Konfiguration für das gesamte System

# API ZUGANG
TRENDYOL_SELLER_ID = "1151288"           # Ihre Seller ID
TRENDYOL_API_KEY = "8U4j0T0sApYRzEujrWBe" # API Key
TRENDYOL_API_SECRET = "Ewpp9UgsKkKd0MOvcVdy" # API Secret
TRENDYOL_BASE_URL = "https://apigw.trendyol.com"  # Live API
# TRENDYOL_BASE_URL = "https://stageapigw.trendyol.com"  # Stage API

# PREISKALKULATION
EXCHANGE_RATE_USD_TRY = 32.0             # Wechselkurs
PROFIT_MARGIN_PERCENT = 100.0            # Gewinnmarge in %
VAT_RATE = 20                            # KDV Oranı (0,1,10,20)

# MARKTPLÄTZE
ENABLE_TRENDYOL = True                   # Trendyol aktivieren
ENABLE_HEPSIBURADA = False               # Hepsiburada (noch nicht konfiguriert)

# DATEIPFADE
PDF_PATH = "FULLTECH&AUHMA_D_LİSTE_03.03.2026.pdf"
```

### 3. pdf_extractor.py - PDF-EXTRAKTION
```python
# Extrahiert Produkte und Bilder aus PDF Dateien

# FUNKTIONEN:
# - extract_products_from_pdf(pdf_path): Extrahiert alle Produkte
# - extract_images_from_pdf(pdf_path): Extrahiert alle Bilder
# - find_product_models(text): Findet Modellnamen im Text

# ERKENNTE DATEN:
# - Modellnamen (FH7, FC24, etc.)
# - Preise (wenn verfügbar)
# - Beschreibungen
# - Bilder (als JPEG/PNG gespeichert)

# AUSGABE:
# - produkt_bilder/: Extrahiere Bilder
# - JSON mit Produktdaten
```

### 4. web_data_enricher.py - WEB-SCRAPING
```python
# Bereichert Produkte mit Web-Daten von Cimri.com

# FUNKTIONEN:
# - enrich_products(products): Holt Daten für alle Produkte
# - get_product_data(model): Holt Daten für ein Modell

# GESUCHTE DATEN:
# - Aktuelle Preise
# - Produktbilder
# - Detaillierte Beschreibungen
# - Kundenbewertungen

# TECHNIK:
# - Playwright für Browser-Automation
# - Stealth Mode um Blockierung zu vermeiden
# - Async für parallele Requests
```

### 5. marketplace_uploader.py - API-UPLOAD
```python
# Lädt Produkte zu Marktplätzen hoch

# UNTERSTÜTZTE MARKTPLÄTZE:
# - Trendyol (vollständig implementiert)
# - Hepsiburada (grundlegend)

# TRENDYOL UPLOAD:
# - Verwendet offizielle Trendyol API
# - Batch-Upload für mehrere Produkte
# - Automatische Preis-Kalkulation
# - Generic Brand Support (Atolye StandArt)

# PFLICHTFELDER FÜR TRENDYOL:
# - barcode: Eindeutiger Barcode
# - title: Produkttitel (max 100 Zeichen)
# - brandId: Marken-ID (1010087 für Generic)
# - categoryId: Kategorie-ID (1071 für Elektronik)
# - quantity: Lagerbestand
# - salePrice/listPrice: Preise in TRY
# - vatRate: KDV (0,1,10,20)
# - cargoCompanyId: Kargofirma (10 für Trendyol Express)
# - dimensionalWeight: Desi Gewicht
# - images: Mindestens 1 Bild (1200x1800)
# - attributes: Mindestens Farbe und Zustand
```

### 6. test_system.py - SYSTEMTEST
```python
# Testet das gesamte System

# GETESTETE KOMPONENTEN:
# 1. Python Module: pdfplumber, pandas, requests, etc.
# 2. Eigene Module: config, pdf_extractor, etc.
# 3. Dateien: PDF existiert, Bilder extrahiert
# 4. Verzeichnisse: output/, exports/, produkt_bilder/
# 5. Konfiguration: API Keys, Preiseinstellungen

# AUSFÜHRUNG:
python test_system.py

# ERWARTETE AUSGABE:
# - ✓ Alle Module importierbar
# - ✓ PDF gefunden und lesbar
# - ✓ Verzeichnisse existieren
# - ✓ Konfiguration korrekt
```

### 7. pipeline_gui.py - GRAFISCHE OBERFLÄCHE
```python
# Modernes GUI für die Pipeline

# FUNKTIONEN:
# - PDF auswählen (Dateidialog)
# - Pipeline-Schritte einzeln ausführen
# - Batch Status prüfen (Trendyol)
# - Ergebnisse anzeigen
# - Echtzeit-Logging

# BEDEUTUNG DER BUTTONS:
# 1. PDF auswählen: Wählt PDF für Verarbeitung
# 2. System testen: Führt Systemtest aus
# 3. PDF extrahieren: Nur PDF-Analyse
# 4. Web-Daten holen: Nur Web-Scraping
# 5. Vollständige Pipeline: Alles in einem
# 6. Batch Status prüfen: Trendyol Uploads prüfen
# 7. Ergebnisse anzeigen: Lokale Dateien zeigen

# START:
python pipeline_gui.py
```

### 8. test_trendyol_api.py - API-TEST
```python
# Testet die Trendyol API Verbindung

# GETESTETE ENDPOINTS:
# 1. Authentication: API Keys korrekt?
# 2. Addresses: Adressen verfügbar?
# 3. Brands: Marken abrufbar?
# 4. Categories: Kategorien abrufbar?
# 5. Product Upload: Kann hochladen?

# FEHLERCODES:
# - 200: Erfolg
# - 400: Bad Request (falsche Daten)
# - 401: Unauthorized (falsche API Keys)
# - 403: Forbidden (IP nicht whitelisted)
# - 409: Conflict (Rate Limit aktiv)

# AUSFÜHRUNG:
python test_trendyol_api.py
```

### 9. upload_example_product.py - BEISPIEL-UPLOAD
```python
# Lädt ein komplettes Beispiel-Produkt zu Trendyol hoch

# PRODUKT-DETAILS:
# - Modell: FH7 (FULLTECH Ladegerät)
# - Titel: FULLTECH FH7 Hizli Sarj Cihazi
# - Kategorie: Elektronik (ID: 1071)
# - Marke: Atolye StandArt (Generic, ID: 1010087)
# - Preis: 240 TRY (VK), 288 TRY (LP)
# - Menge: 10 Stück
# - Attribute: 9 (Farbe, Garantie, Leistung, etc.)

# ZWECK:
# - Zeigt korrektes Datenformat
# - Testet API-Akzeptanz
# - Dient als Vorlage für eigene Produkte

# AUSFÜHRUNG:
python upload_example_product.py
```

## 🔧 FEHLERBEHEBUNG

### Häufige Fehler und Lösungen:

#### 1. "ModuleNotFoundError: No module named 'pdfplumber'"
```bash
# Lösung: Module installieren
pip install -r requirements.txt
```

#### 2. "API Error 401: Unauthorized"
```
# Lösung: API Keys prüfen
1. Api Key.txt öffnen
2. Seller ID, API Key, Secret prüfen
3. In config.py eintragen
```

#### 3. "API Error 403: Forbidden"
```
# Lösung: IP Whitelisting
1. In Seller Center Ihre IP freischalten
2. Oder von anderem Netzwerk testen
3. Stage API verwenden
```

#### 4. "API Error 409: Conflict"
```
# Lösung: Rate Limit
1. 15-30 Minuten warten
2. Weniger Produkte auf einmal hochladen
3. Batch-Upload verwenden
```

#### 5. "Produkt erscheint nicht im Seller Center"
```
# Lösung: Approval Prozess
1. 1-24 Stunden warten (manuelle Freigabe)
2. Alle Sektionen prüfen:
   - Products → All Products
   - Products → Pending Approval
   - Products → Rejected
   - Products → Drafts
```

#### 6. "UnicodeEncodeError" (türkische Zeichen)
```python
# Lösung: ASCII verwenden
# In Skripten türkische Zeichen ersetzen:
"Hızlı" → "Hizli"
"Şarj" → "Sarj"
"çıkış" → "cikis"
```

## 🎯 BEST PRACTICES

### Für erfolgreiche Uploads:
1. **Generic Brand verwenden** (Atolye StandArt, ID: 1010087)
2. **VAT Rate 20** (nicht 18!)
3. **Bilder:** 1200x1800 Pixel, weißer Hintergrund
4. **Beschreibung:** 50-500 Zeichen
5. **Attribute:** Mindestens Farbe und Zustand
6. **Preise:** salePrice < listPrice

### Für Massen-Upload:
1. **Zuerst testen** mit 1-2 Produkten
2. **Warten** auf Approval (24h)
3. **Dann** alle Produkte hochladen
4. **Batch-Upload** für Performance

### Für Produktion:
1. **FULLTECH Brand** registrieren lassen
2. **Eigene Bilder** erstellen (1200x1800)
3. **HTML Beschreibungen** hinzufügen
4. **Preis-Monitoring** implementieren

## 📞 SUPPORT

### Trendyol Support:
- Seller Center: https://seller.trendyol.com
- API Dokumentation: https://developers.trendyol.com
- Telefon: 0850 333 0 555

### System Support:
- Alle Skripte sind dokumentiert
- GUI für einfache Bedienung
- Test-Skripte für Fehlersuche

## 🔄 UPDATES

### Geplante Erweiterungen:
1. **Mehr Marktplätze:** Amazon, N11, GG
2. **Bildoptimierung:** Automatische Größenanpassung
3. **Preis-Monitoring:** Konkurrenzanalyse
4. **Lager-Sync:** Automatische Bestandsführung
5. **Bestellungen:** Automatische Auftragsabwicklung

## 📄 LIZENZ

Dieses System wurde für FULLTECH/AUHMA entwickelt.
Alle Rechte vorbehalten.

## 🏁 FAZIT

Sie haben jetzt ein komplettes System für:
1. ✅ PDF-Extraktion (59 Produkte + 316 Bilder)
2. ✅ Web-Scraping (Preise, Bilder, Beschreibungen)
3. ✅ Preis-Kalkulation (mit Marge, KDV, Versand)
4. ✅ API-Upload (zu Trendyol)
5. ✅ GUI-Steuerung (einfache Bedienung)
6. ✅ Monitoring (Batch Status, Logging)

**Startbereit für Produktion!**
```