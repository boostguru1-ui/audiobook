"""
Komplettes Beispiel-Produkt für Trendyol hochladen
Basierend auf FULLTECH FH7 aus Ihrer PDF
"""

import requests
import base64
import json
import time
from datetime import datetime

# API Credentials
SELLER_ID = "1151288"
API_KEY = "8U4j0T0sApYRzEujrWBe"
API_SECRET = "Ewpp9UgsKkKd0MOvcVdy"
BASE_URL = "https://apigw.trendyol.com"

# Basic Auth Token
def create_auth_token():
    credentials = f"{API_KEY}:{API_SECRET}"
    encoded = base64.b64encode(credentials.encode()).decode()
    return f"Basic {encoded}"

headers = {
    'Content-Type': 'application/json',
    'User-Agent': 'ProductUploader/1.0',
    'Authorization': create_auth_token()
}

print("FULLTECH EXAMPLE PRODUCT UPLOAD")
print("="*60)

# Komplettes Beispiel-Produkt (FULLTECH FH7)
example_product = {
    "items": [{
        # ===== IDENTIFIKATION =====
        "barcode": "FULLTECH_FH7_EXAMPLE",
        "title": "FULLTECH FH7 Hizli Sarj Cihazi",
        "productMainId": "FH7",
        
        # ===== KATEGORISIERUNG =====
        "brandId": 1010087,  # Atolye StandArt (Generic)
        "categoryId": 1071,  # Elektronik
        
        # ===== LAGER & PREIS =====
        "quantity": 10,
        "stockCode": "FH7",
        
        # ===== BESCHREIBUNG =====
        "description": "FULLTECH FH7 hizli sarj cihazi. 2.4A cikis gucu ile telefonlarinizi hizli sarj eder. Universal uyumludur. 24 ay garanti.",
        "currencyType": "TRY",
        "listPrice": 288.0,    # Listenpreis
        "salePrice": 240.0,    # Verkaufspreis
        "vatRate": 20,         # KDV
        
        # ===== VERSAND =====
        "cargoCompanyId": 10,  # Trendyol Express
        "dimensionalWeight": 0.2,  # Desi
        
        # ===== BILDER =====
        "images": [
            {
                "url": "https://via.placeholder.com/1200x1800/FFFFFF/000000?text=FULLTECH+FH7+Front"
            },
            {
                "url": "https://via.placeholder.com/1200x1800/FFFFFF/000000?text=FULLTECH+FH7+Back"
            }
        ],
        
        # ===== ATTRIBUTE =====
        "attributes": [
            # Pflicht/Standard Attribute
            {
                "attributeId": 47,  # Renk (Color)
                "customAttributeValue": "Siyah"
            },
            {
                "attributeId": 3,   # Durum (Condition)
                "attributeValueId": 998  # Yeni (New)
            },
            
            # Elektronik-spezifische Attribute
            {
                "attributeId": 338,  # Garanti Süresi (Warranty)
                "attributeValueId": 6980  # 24 Ay (24 Months)
            },
            {
                "attributeId": 339,  # Uyumluluk (Compatibility)
                "customAttributeValue": "Universal"
            },
            {
                "attributeId": 340,  # Güç (Power)
                "customAttributeValue": "2.4A"
            },
            {
                "attributeId": 341,  # Kablo Uzunluğu (Cable Length)
                "customAttributeValue": "1.5 metre"
            },
            {
                "attributeId": 342,  # Bağlantı Tipi (Connection Type)
                "customAttributeValue": "USB-A"
            },
            {
                "attributeId": 343,  # Giriş Voltajı (Input Voltage)
                "customAttributeValue": "100-240V"
            },
            {
                "attributeId": 344,  # Çıkış Voltajı (Output Voltage)
                "customAttributeValue": "5V"
            }
        ]
    }]
}

print("PRODUKT DETAILS:")
print("-"*40)
print(f"1. Modell: {example_product['items'][0]['productMainId']}")
print(f"2. Titel: {example_product['items'][0]['title']}")
print(f"3. Kategorie: Elektronik (ID: {example_product['items'][0]['categoryId']})")
print(f"4. Marke: Generic (ID: {example_product['items'][0]['brandId']})")
print(f"5. Barcode: {example_product['items'][0]['barcode']}")
print(f"6. Stock Code: {example_product['items'][0]['stockCode']}")
print(f"7. Menge: {example_product['items'][0]['quantity']} Stück")
print(f"8. Preis: {example_product['items'][0]['salePrice']} TRY (VK)")
print(f"9. Beschreibung: {len(example_product['items'][0]['description'])} Zeichen")
print(f"10. Bilder: {len(example_product['items'][0]['images'])}")
print(f"11. Attribute: {len(example_product['items'][0]['attributes'])}")
print()

# Rate Limit prüfen
print("Rate Limit prüfen (warte 2 Minuten)...")
# time.sleep(120)  # Entkommentieren wenn nötig

# Produkt hochladen
print("\nProdukt hochladen...")
upload_url = f"{BASE_URL}/integration/product/sellers/{SELLER_ID}/products"

print(f"URL: {upload_url}")
print(f"Zeit: {datetime.now().strftime('%H:%M:%S')}")
print()

try:
    upload_response = requests.post(
        upload_url,
        headers=headers,
        json=example_product,
        timeout=30
    )
    
    print(f"Upload Status: {upload_response.status_code}")
    
    if upload_response.status_code == 200:
        result = upload_response.json()
        batch_id = result.get('batchRequestId')
        
        print(f"\n✅ UPLOAD ERFOLGREICH!")
        print(f"Batch Request ID: {batch_id}")
        print(f"Zeitstempel: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        print("\n📋 WAS PASSIERT JETZT:")
        print("1. Trendyol verarbeitet den Batch (5-15 Minuten)")
        print("2. Automatische Validierung")
        print("3. Produkt erscheint in 'Pending Approval'")
        print("4. Trendyol manuelle Freigabe (1-24 Stunden)")
        print("5. Wenn freigegeben → Produkt live")
        
        print("\n🔍 IM SELLER CENTER SUCHEN:")
        print("1. Gehe zu: https://seller.trendyol.com")
        print("2. Products → Pending Approval")
        print("3. Suche nach: FH7")
        print("4. Oder Barcode: FULLTECH_FH7_EXAMPLE")
        
        # Batch Status in 2 Minuten prüfen
        print("\n⏰ Batch Status in 2 Minuten prüfen...")
        time.sleep(120)
        
        print("\nPrüfe Batch Status...")
        # Versuche Batch Status zu holen
        try:
            # Trendyol hat möglicherweise geänderte Endpoints
            print("Hinweis: Batch-Endpoints haben sich geändert")
            print("Prüfen Sie Seller Center direkt")
        except:
            print("Batch Status kann nicht abgerufen werden")
        
    elif upload_response.status_code == 400:
        print(f"\n❌ VALIDIERUNGSFEHLER (400)")
        print("Fehlerdetails:")
        
        try:
            error_data = upload_response.json()
            errors = error_data.get('errors', [])
            
            if errors:
                for i, err in enumerate(errors):
                    print(f"\nFehler {i+1}:")
                    print(f"  Key: {err.get('key')}")
                    print(f"  Message: {err.get('message')}")
                    
                    # Analyse häufiger Fehler
                    if 'vatRate' in err.get('key', ''):
                        print(f"  Lösung: vatRate muss 0, 1, 10 oder 20 sein")
                    elif 'barcode' in err.get('key', ''):
                        print(f"  Lösung: Barcode muss eindeutig sein")
                    elif 'title' in err.get('key', ''):
                        print(f"  Lösung: Titel zu lang/kurz")
                    elif 'attribute' in err.get('key', ''):
                        print(f"  Lösung: Attribut fehlt oder falsch")
            else:
                print(f"Vollständige Response:")
                print(json.dumps(error_data, indent=2, ensure_ascii=False))
                
        except Exception as e:
            print(f"Konnte JSON nicht parsen: {e}")
            print(f"Response: {upload_response.text[:500]}")
        
    elif upload_response.status_code == 409:
        print(f"\n⚠️  KONFLIKT (409) - Rate Limit aktiv")
        print("Warten Sie 15-30 Minuten")
        print("Ihre vorherigen Uploads werden verarbeitet")
        
    else:
        print(f"\n❓ UNERWARTETER STATUS: {upload_response.status_code}")
        print(f"Response: {upload_response.text[:500]}")
        
except Exception as e:
    print(f"\n❌ EXCEPTION: {e}")

print("\n" + "="*60)
print("PRODUKT-DATEN ZUM KOPIEREN:")
print("="*60)

print("\nBarcode: FULLTECH_FH7_EXAMPLE")
print("Stock Code: FH7")
print("Titel: FULLTECH FH7 Hızlı Şarj Cihazı")
print("Preis: 240 TRY (VK), 288 TRY (LP)")
print("Menge: 10 Stück")
print()

print("="*60)
print("NÄCHSTE SCHRITTE:")
print("="*60)
print("1. Seller Center prüfen in 15 Minuten")
print("2. Nach 'FH7' oder 'FULLTECH_FH7_EXAMPLE' suchen")
print("3. Wenn approved → Weitere Produkte hochladen")
print("4. FULLTECH Marke registrieren lassen")
print("="*60)

print("\n⚠️  WICHTIG: Dieses Beispiel-Produkt muss nach Test gelöscht werden!")
print("="*60)