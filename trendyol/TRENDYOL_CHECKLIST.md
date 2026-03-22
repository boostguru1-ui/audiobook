# TRENDYOL PRODUKT-UPLOAD CHECKLISTE

## 📋 VORBEREITUNG

### 1. Trendyol Seller Account
- [ ] Seller Center Zugang
- [ ] API Zugang beantragt
- [ ] Seller ID, API Key, API Secret

### 2. Adressen konfigurieren
- [ ] Sevkiyat Adresi (Versandadresse) ID
- [ ] İade Adresi (Rückgabeadresse) ID

### 3. Kargo Firmen
- [ ] Trendyol Express aktiviert
- [ ] Oder eigene Kargofirma (Yurtiçi, Aras, MNG, PTT)

## 🏷️ PRODUKTDATEN

### Pflichtfelder:
- [ ] **Barcode** (EAN/UPC oder eigener)
- [ ] **Stock Code** (eindeutige SKU)
- [ ] **Title** (max 100 Zeichen)
- [ ] **Product Main ID** (für Varianten)
- [ ] **Category ID** (korrekte Trendyol Kategorie)
- [ ] **Brand ID** (Trendyol Marken-ID)
- [ ] **Quantity** (Stückzahl)
- [ ] **Sale Price** (Verkaufspreis TSF)
- [ ] **List Price** (Listenpreis, muss > Sale Price)
- [ ] **VAT Rate** (0, 1, 10, 20%)
- [ ] **Currency Type** (TRY)
- [ ] **Cargo Company ID** (Kargofirma)
- [ ] **Dimensional Weight** (Desi)

### Bilder (max 8):
- [ ] Format: 1200x1800 Pixel
- [ ] Auflösung: 96 DPI
- [ ] Hintergrund: Weiß
- [ ] HTTPS URLs
- [ ] Keine Wasserzeichen/Texte

### Attribute (abhängig von Kategorie):
- [ ] **Renk** (Farbe)
- [ ] **Garanti Süresi** (Garantie in Monaten)
- [ ] **Uyumluluk** (Kompatibilität)
- [ ] **Güç** (Leistung bei Elektronik)
- [ ] **Kablo Uzunluğu** (Kabellänge)
- [ ] **Bağlantı Tipi** (Anschlusstyp)

## 💰 PREISKALKULATION

### Formel:
```
Verkaufspreis = 
  Einkaufspreis (USD) × Wechselkurs (TRY) +
  + Marge (100-150%) +
  + KDV (18%) +
  + Trendyol Kommission (10-20%) +
  + Versandkosten (≈50 TRY) +
  + Retouren/Risiko (5-10%)
```

### Beispiel FH7 Ladegerät:
```
Einkauf: $45 × 32 = 1.440 TRY
+ Marge 100%: +1.440 TRY
+ KDV 18%: +518 TRY
+ Kommission 15%: +432 TRY
+ Versand: +50 TRY
+ Risiko: +144 TRY
----------------------------
Verkaufspreis: ≈ 4.024 TRY
Listenpreis: ≈ 4.829 TRY (+20%)
```

## 🚚 VERSAND

### Optionen:
1. **Trendyol Express** (Empfohlen für Neue):
   - Trendyol kümmert sich um alles
   - Einfache Abrechnung
   - Cargo Company ID: 10

2. **Eigener Versand**:
   - Vertrag mit Kargofirma benötigt
   - Mehr Kontrolle, mehr Aufwand
   - IDs: 11(Yurtiçi), 12(Aras), 13(MNG), 14(PTT)

### Lieferzeiten:
- Standard: 3-5 Werktage
- Express: 1-2 Werktage
- Same Day: Bei Bestellung vor 12:00

## ⚠️ HÄUFIGSTE FEHLER

### 1. Kategorie-Fehler:
- Falsche Category ID
- Fehlende Pflicht-Attribute
- Unvollständige Attribut-Werte

### 2. Bild-Fehler:
- Falsche Dimensionen
- Kein HTTPS
- Wasserzeichen/Text
- Dunkler Hintergrund

### 3. Preis-Fehler:
- List Price ≤ Sale Price
- Falsche VAT Rate
- Keine TRY Währung

### 4. Barcode-Fehler:
- Zu lange (>40 Zeichen)
- Ungültige Zeichen
- Nicht eindeutig

## 🔧 SYSTEM KONFIGURATION

### config.py Einstellungen:
```python
# API Zugang
trendyol_seller_id = "IHR_SELLER_ID"
trendyol_api_key = "IHR_API_KEY"
trendyol_api_secret = "IHR_API_SECRET"

# Adressen
trendyol_shipment_address_id = 12345  # Sevkiyat Adresi
trendyol_return_address_id = 12346    # İade Adresi

# Preise
exchange_rate_usd_try = 32.0
profit_margin_percent = 100.0
vat_rate = 18

# Versand
cargo_company_id = 10  # Trendyol Express
delivery_duration = 3   # 3 Tage
```

### Api Key.txt Format:
```
Trendyol Seller ID: TN123456
Trendyol API Key: abcdef123456
Trendyol API Secret: xyz789
Trendyol Shipment Address ID: 12345
Trendyol Return Address ID: 12346
Hepsiburada Merchant ID: HB123456
Hepsiburada API Key: hb_abcdef
```

## 🚀 ERSTE SCHRITTE

1. **Test mit Stage API:**
   ```bash
   python run_pipeline.py --no-upload
   ```

2. **API Test (ohne Upload):**
   ```bash
   # Nur Formatierung testen
   python -c "from marketplace_uploader import TrendyolUploader; uploader = TrendyolUploader()"
   ```

3. **Ersten Upload testen:**
   ```bash
   # Nur 1 Produkt
   python run_pipeline.py --no-upload
   # Dann manuell JSON prüfen
   # Dann mit --test flag (wenn implementiert)
   ```

4. **Live Upload:**
   ```bash
   # Komplett
   python run_pipeline.py
   ```

## 📞 SUPPORT

- Trendyol Seller Support: 0850 333 0 555
- API Dokumentation: https://developers.trendyol.com
- Seller Center: https://seller.trendyol.com

## 🆘 BEI PROBLEMEN

1. **API Fehler:** Batch Request ID prüfen
2. **Produkt abgelehnt:** Attribute/Kategorie prüfen
3. **Bilder fehlen:** URLs auf Verfügbarkeit prüfen
4. **Preis falsch:** Kalkulation überprüfen
```