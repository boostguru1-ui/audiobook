# SKRIPTE ÜBERSICHT - ALLE DATEIEN MIT FUNKTIONEN

## 🏆 KERN-SKRIPTE (MUSS MAN KENNEN)

### 1. run_pipeline.py - HAUPT-STEUERUNG
```bash
# Komplette Pipeline
python run_pipeline.py

# Nur Extraktion (kein Upload)
python run_pipeline.py --no-upload

# Spezifische PDF
python run_pipeline.py --pdf "meine_datei.pdf"
```
**Funktionen:**
- Extrahiert 59 Produkte + 316 Bilder aus PDF
- Holt Web-Daten (Preise, Bilder, Beschreibungen)
- Kalkuliert Preise (Marge, KDV, Versand)
- Exportiert zu JSON, Excel, CSV
- Lädt zu Trendyol/Hepsiburada hoch

---

### 2. pipeline_gui.py - GRAFISCHE OBERFLÄCHE
```bash
# GUI starten
python pipeline_gui.py
```
**Funktionen:**
- PDF auswählen (Dateidialog)
- Pipeline-Schritte einzeln ausführen
- Batch Status prüfen (Trendyol Uploads)
- Ergebnisse anzeigen
- Echtzeit-Logging

**Buttons:**
1. 📄 PDF auswählen
2. 🔧 System testen
3. 📊 PDF extrahieren
4. 🌐 Web-Daten holen
5. 🚀 Vollständige Pipeline
6. 📋 Batch Status prüfen
7. 📁 Ergebnisse anzeigen

---

### 3. config.py - KONFIGURATION
```python
# In anderen Skripten importieren
from config import config
print(config.trendyol_seller_id)
```
**Enthält:**
- API Keys (Trendyol, Hepsiburada)
- Preiseinstellungen (Wechselkurs, Marge, KDV)
- Dateipfade
- Web Scraping Einstellungen

---

## 🔧 HILFS-SKRIPTE (FÜR TESTS)

### 4. test_system.py - SYSTEMTEST
```bash
# Kompletter Systemtest
python test_system.py
```
**Prüft:**
- ✅ Alle Python Module
- ✅ Eigene Skripte
- ✅ PDF Datei
- ✅ Verzeichnisse
- ✅ Konfiguration
- ✅ API Keys

---

### 5. test_trendyol_api.py - API-TEST
```bash
# Trendyol API testen
python test_trendyol_api.py
```
**Testet:**
- 🔐 Authentication (API Keys)
- 🏠 Addresses (Versandadressen)
- 🏷️ Brands (Marken)
- 📂 Categories (Kategorien)
- 📤 Product Upload

---

### 6. upload_example_product.py - BEISPIEL
```bash
# Beispiel-Produkt hochladen
python upload_example_product.py
```
**Zeigt:**
- 📝 Korrektes Datenformat für Trendyol
- 🏷️ Alle benötigten Attribute
- 💰 Preis-Kalkulation
- 🖼️ Bild-Integration

---

### 7. check_upload_status.py - STATUS
```bash
# Upload Status prüfen
python check_upload_status.py
```
**Prüft:**
- 📊 Batch Status
- ⏱️ Verarbeitungszeit
- ❌ Fehlermeldungen
- ✅ Erfolgsmeldungen

---

## 📁 MODULE (WERDEN IMPORTIERT)

### 8. pdf_extractor.py - PDF-EXTRAKTION
```python
# In run_pipeline.py verwendet
from pdf_extractor import extract_products_from_pdf
products = extract_products_from_pdf("datei.pdf")
```
**Extrahiert:**
- 📄 59 Produkte aus PDF
- 🖼️ 316 Bilder (als JPEG/PNG)
- 🔤 Modellnamen (FH7, FC24, etc.)
- 💰 Preise (wenn verfügbar)

---

### 9. web_data_enricher.py - WEB-SCRAPING
```python
# In run_pipeline.py verwendet
from web_data_enricher import WebDataEnricher
enricher = WebDataEnricher()
enriched = await enricher.enrich_products(products)
```
**Holt von Cimri.com:**
- 💵 Aktuelle Preise
- 🖼️ Produktbilder
- 📝 Detaillierte Beschreibungen
- ⭐ Kundenbewertungen

---

### 10. marketplace_uploader.py - API-UPLOAD
```python
# In run_pipeline.py verwendet
from marketplace_uploader import TrendyolUploader
uploader = TrendyolUploader()
result = uploader.upload_products(products)
```
**Unterstützt:**
- 🛒 Trendyol (vollständig)
- 🛍️ Hepsiburada (grundlegend)
- 📦 Batch-Upload
- 💰 Automatische Preis-Kalkulation

---

## 🚀 STARTER-SKRIPTE (EINFACH)

### 11. start.bat / start_simple.bat - WINDOWS
```bash
# Doppelklick oder:
start.bat
start_simple.bat
```
**Menü:**
1. System testen
2. Pipeline ohne Upload
3. Pipeline mit Upload
4. UI starten
5. Ergebnisse anzeigen
6. Beenden

---

### 12. requirements.txt - ABHÄNGIGKEITEN
```bash
# Alle benötigten Pakete installieren
pip install -r requirements.txt
```
**Enthält:**
- pdfplumber (PDF Lesen)
- pandas (Excel Export)
- requests (API Calls)
- playwright (Web Scraping)
- customtkinter (GUI)

---

## 📊 EXPORT-SKRIPTE (DATEN)

### 13. get_required_attributes.py - ATTRIBUTE
```bash
# Pflichtattribute für Trendyol holen
python get_required_attributes.py
```
**Zeigt:**
- 📋 Pflichtfelder für Kategorien
- 🏷️ Attribute IDs
- 📝 Beispiel-Format

---

### 14. find_generic_brand.py - GENERIC BRAND
```bash
# Generic Marken finden
python find_generic_brand.py
```
**Findet:**
- 🏷️ Generic Marken bei Trendyol
- 🔢 Brand IDs
- ✅ Empfehlungen

---

## 📈 MONITORING (ÜBERWACHUNG)

### 15. check_batch_status.py - BATCH STATUS
```bash
# Batch Verarbeitung prüfen
python check_batch_status.py
```
**Überwacht:**
- ⏱️ Verarbeitungsstatus
- ✅ Erfolg/Fehler
- 📅 Erstellungszeit
- 📋 Item Count

---

## 🎯 WICHTIGSTE SKRIPTE FÜR SIE

### Für den START:
1. `test_system.py` - System prüfen
2. `pipeline_gui.py` - GUI verwenden
3. `run_pipeline.py --no-upload` - Testlauf

### Für UPLOADS:
1. `upload_example_product.py` - Beispiel testen
2. `run_pipeline.py` - Komplett
3. `check_batch_status.py` - Status prüfen

### Für PROBLEME:
1. `test_trendyol_api.py` - API testen
2. `test_system.py` - System prüfen
3. `check_upload_status.py` - Fehler finden

---

## 📞 HILFE BEI PROBLEMEN

### Encoding Fehler (türkische Zeichen):
```bash
# In PowerShell:
chcp 65001
python skript.py
```

### Module nicht gefunden:
```bash
pip install -r requirements.txt
```

### Playwright Probleme:
```bash
python -m playwright install chromium
```

### API Fehler 401/403:
```bash
# Api Key.txt prüfen
# IP Whitelisting prüfen
# Stage API testen
```

---

## ✅ ZUSAMMENFASSUNG

### Sie haben jetzt:
- 🏗️ **1 Haupt-Pipeline** (run_pipeline.py)
- 🎨 **1 GUI** (pipeline_gui.py)
- ⚙️ **3 Module** (PDF, Web, API)
- 🧪 **5 Test-Skripte**
- 📊 **2 Export-Skripte**
- 🚀 **2 Starter-Skripte**

### Starten Sie mit:
```bash
# 1. Installation
pip install -r requirements.txt

# 2. System test
python test_system.py

# 3. GUI starten
python pipeline_gui.py

# 4. Pipeline testen
python run_pipeline.py --no-upload
```

**Viel Erfolg!** 🚀
