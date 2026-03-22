# config.py - VOLLSTÄNDIGE DOKUMENTATION

## 📋 ÜBERSICHT

`config.py` ist die **zentrale Konfigurationsdatei** für das gesamte System.
Hier werden alle API Keys, Preiseinstellungen und Pfade konfiguriert.

## 🏗️ STRUKTUR

```python
from typing import Optional
from pydantic import BaseSettings

class Config(BaseSettings):
    # Alle Einstellungen hier
    
# Globale Instanz
config = Config()
```

## ⚙️ KONFIGURATIONSPARAMETER

### 1. PDF KONFIGURATION
```python
pdf_path: str = "FULLTECH&AUHMA_D_LİSTE_03.03.2026.pdf"
# Pfad zur PDF-Datei mit Produktdaten
# Ändern: Wenn Sie eine andere PDF verwenden
```

### 2. PREISKALKULATION
```python
exchange_rate_usd_try: float = 32.0
# Wechselkurs USD zu TRY
# Aktualisieren: Täglich prüfen

profit_margin_percent: float = 100.0
# Gewinnmarge in Prozent
# 100% = Doppelter Einkaufspreis

vat_rate: int = 20  # KDV Oranı: 0, 1, 10, 20
# Mehrwertsteuer in Türkei
# WICHTIG: Nur 0, 1, 10 oder 20!
# Seit 10. Juli: 18 nicht mehr erlaubt
```

### 3. TRENDYOL API KONFIGURATION
```python
trendyol_seller_id: Optional[str] = "1151288"
# Ihre Trendyol Seller ID
# Finden: Seller Center → Account Settings

trendyol_api_key: Optional[str] = "8U4j0T0sApYRzEujrWBe"
# API Key für Authentifizierung
# Geheim halten! Nicht teilen!

trendyol_api_secret: Optional[str] = "Ewpp9UgsKkKd0MOvcVdy"
# API Secret für Authentifizierung
# Geheim halten! Nicht teilen!

trendyol_base_url: str = "https://apigw.trendyol.com"  # Live API
# API Basis-URL
# LIVE: https://apigw.trendyol.com
# STAGE (Test): https://stageapigw.trendyol.com
# Empfehlung: Erst Stage testen

trendyol_shipment_address_id: Optional[int] = None
# Versandadress-ID
# Wird automatisch ermittelt wenn None

trendyol_return_address_id: Optional[int] = None
# Rückgabeadress-ID
# Wird automatisch ermittelt wenn None
```

### 4. GENERIC BRAND KONFIGURATION
```python
generic_brand_id: int = 1010087
# Generic Brand ID für Trendyol
# Aktuell: Atolye StandArt
# Wird verwendet solange FULLTECH nicht registriert
```

### 5. MARKTPLATZ-AKTIVIERUNG
```python
enable_trendyol: bool = True
# Trendyol Upload aktivieren/deaktivieren

enable_hepsiburada: bool = True
# Hepsiburada Upload
# Aktuell deaktiviert (keine API Keys)
```

### 6. WEB SCRAPING KONFIGURATION
```python
max_concurrent_requests: int = 5
# Maximale parallele Web-Requests
# Zu viele = Blockierung
# Empfehlung: 3-5

request_timeout: int = 30
# Timeout in Sekunden
# Zu kurz = Timeout Fehler
# Zu lang = Langsame Verarbeitung

user_agent: str = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
# User-Agent für Web-Requests
# Simuliert normalen Browser
```

### 7. VERZEICHNISKONFIGURATION
```python
output_dir: str = "output"
# Verzeichnis für JSON Exporte
# Wird automatisch erstellt

exports_dir: str = "exports"
# Verzeichnis für Excel/CSV Exporte
# Wird automatisch erstellt

images_dir: str = "produkt_bilder"
# Verzeichnis für extrahierte Bilder
# Wird automatisch erstellt

download_dir: str = "download"
# Verzeichnis für Downloads
# Wird automatisch erstellt
```

## 🔧 KONFIGURATION ANPASSEN

### Methode 1: Datei direkt bearbeiten
```python
# In config.py ändern:
trendyol_seller_id = "IHRE_ID"
trendyol_api_key = "IHR_KEY"
trendyol_api_secret = "IHR_SECRET"
```

### Methode 2: .env Datei verwenden
```bash
# .env Datei erstellen:
TRENDYOL_SELLER_ID="1151288"
TRENDYOL_API_KEY="8U4j0T0sApYRzEujrWBe"
TRENDYOL_API_SECRET="Ewpp9UgsKkKd0MOvcVdy"
EXCHANGE_RATE_USD_TRY="32.5"
```

### Methode 3: Api Key.txt verwenden
```
# Api Key.txt Format:
Trendyol Seller ID: 1151288
Trendyol API Key: 8U4j0T0sApYRzEujrWBe
Trendyol API Secret: Ewpp9UgsKkKd0MOvcVdy
```

## 🚀 BEISPIEL-KONFIGURATION FÜR PRODUKTION

```python
# config.py - Produktionskonfiguration

class Config(BaseSettings):
    # PDF
    pdf_path = "FULLTECH&AUHMA_D_LİSTE_03.03.2026.pdf"
    
    # Preise
    exchange_rate_usd_try = 32.5  # Aktueller Kurs
    profit_margin_percent = 120.0  # 120% Marge
    vat_rate = 20  # KDV 20%
    
    # Trendyol API (Live)
    trendyol_seller_id = "1151288"
    trendyol_api_key = "8U4j0T0sApYRzEujrWBe"
    trendyol_api_secret = "Ewpp9UgsKkKd0MOvcVdy"
    trendyol_base_url = "https://apigw.trendyol.com"
    
    # Generic Brand
    generic_brand_id = 1010087  # Atolye StandArt
    
    # Web Scraping
    max_concurrent_requests = 3  # Vorsichtig
    request_timeout = 45  # Mehr Zeit
    
    # Verzeichnisse
    output_dir = "output"
    exports_dir = "exports"
    images_dir = "produkt_bilder"
```

## ⚠️ SICHERHEITSHINWEISE

1. **API Keys geheim halten**
   - Nicht in Git commiten
   - Nicht teilen
   - In .env oder separater Datei speichern

2. **Stage API zuerst testen**
   ```python
   trendyol_base_url = "https://stageapigw.trendyol.com"  # Stage
   # Testen, dann auf Live umstellen
   ```

3. **Rate Limits beachten**
   - Max 5 parallele Requests
   - 15-30 Minuten zwischen Uploads
   - Batch-Upload für viele Produkte

## 🔍 KONFIGURATION PRÜFEN

```bash
# System testen
python test_system.py

# Konfiguration anzeigen
python -c "from config import config; print('Seller ID:', config.trendyol_seller_id)"

# API Verbindung testen
python test_trendyol_api.py
```

## 🛠️ FEHLERBEHEBUNG

### Problem: API Keys nicht geladen
```python
# Lösung: In config.py prüfen
print(config.trendyol_api_key)  # Sollte nicht None sein

# Falls None: In Api Key.txt eintragen
```

### Problem: Falsche VAT Rate
```python
# Fehler: "KDV alanına... 0,1,10,20 değerlerinden birisini"
# Lösung: vat_rate auf 20 setzen (nicht 18)
vat_rate = 20  # Korrekt
vat_rate = 18  # Falsch (nicht mehr erlaubt)
```

### Problem: Falsche Base URL
```python
# Stage vs Live verwechselt
trendyol_base_url = "https://apigw.trendyol.com"  # Live
trendyol_base_url = "https://stageapigw.trendyol.com"  # Stage
```

## 📞 SUPPORT

- Trendyol API Docs: https://developers.trendyol.com
- System Dokumentation: DOCUMENTATION.md
- Bei Fragen: config.py prüfen und test_system.py ausführen

## ✅ ZUSAMMENFASSUNG

`config.py` steuert:
- ✅ API Zugänge (Trendyol, Hepsiburada)
- ✅ Preis-Kalkulation (Wechselkurs, Marge, KDV)
- ✅ Web Scraping (Requests, Timeouts)
- ✅ Verzeichnisse (Export-Pfade)
- ✅ Marktplatz-Aktivierung

**WICHTIG:** Nach Änderungen immer `test_system.py` ausführen!
