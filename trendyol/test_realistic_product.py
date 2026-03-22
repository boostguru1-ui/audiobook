"""
Testet ein realistisches Produkt das schneller approved wird
"""

import requests
import base64
import json
import time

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

print("REALISTIC PRODUCT TEST")
print("="*60)

# Realistisches Test-Produkt
# Einfache Kategorie, klare Beschreibung, korrekte Attribute
test_product = {
    "items": [{
        # Identifikation
        "barcode": "TEST_REAL_001",
        "title": "USB Kablosu - Micro USB 1 Metre",
        "productMainId": "USB-CABLE-001",
        
        # Kategorisierung
        "brandId": 1010087,  # Atolye StandArt (Generic)
        "categoryId": 1071,  # Elektronik
        
        # Lager & Preis
        "quantity": 5,
        "stockCode": "USB-CABLE-001",
        
        # Beschreibung (klar und einfach)
        "description": "1 metre Micro USB charging cable. Compatible with all devices. High quality copper wire for fast charging.",
        
        # Preise
        "currencyType": "TRY",
        "listPrice": 75.0,
        "salePrice": 59.0,
        "vatRate": 20,
        
        # Versand
        "cargoCompanyId": 10,  # Trendyol Express
        "dimensionalWeight": 0.05,
        
        # Bild (einfaches Platzhalter)
        "images": [{
            "url": "https://via.placeholder.com/1200x1800/FFFFFF/000000?text=USB+Cable"
        }],
        
        # Attribute (spezifisch für Kabel)
        "attributes": [
            {
                "attributeId": 47,  # Color
                "customAttributeValue": "Siyah"
            },
            {
                "attributeId": 3,  # Condition
                "attributeValueId": 998  # New
            },
            {
                "attributeId": 341,  # Kablo Uzunluğu (Cable Length)
                "customAttributeValue": "1 metre"
            },
            {
                "attributeId": 342,  # Bağlantı Tipi (Connection Type)
                "customAttributeValue": "Micro USB"
            }
        ]
    }]
}

print("Product Details:")
print(f"1. Title: {test_product['items'][0]['title']}")
print(f"2. Category: Elektronik (ID: 1071)")
print(f"3. Brand: Generic (ID: 1010087)")
print(f"4. Price: {test_product['items'][0]['salePrice']} TRY")
print(f"5. Description length: {len(test_product['items'][0]['description'])} chars")
print(f"6. Attributes: {len(test_product['items'][0]['attributes'])} specified")
print()

# Rate Limit prüfen
print("Checking rate limit...")
# Warte 2 Minuten wenn nötig
# time.sleep(120)  # Entkommentieren wenn nötig

# Produkt hochladen
print("Uploading product...")
upload_url = f"{BASE_URL}/integration/product/sellers/{SELLER_ID}/products"

try:
    upload_response = requests.post(
        upload_url,
        headers=headers,
        json=test_product,
        timeout=30
    )
    
    print(f"Upload Status: {upload_response.status_code}")
    
    if upload_response.status_code == 200:
        result = upload_response.json()
        batch_id = result.get('batchRequestId')
        print(f"\n✅ UPLOAD SUCCESSFUL!")
        print(f"Batch Request ID: {batch_id}")
        print(f"Timestamp: {time.strftime('%Y-%m-%d %H:%M:%S')}")
        
        print("\n📋 WHAT HAPPENS NEXT:")
        print("1. Trendyol processes the batch (5-15 minutes)")
        print("2. Automatic validation checks")
        print("3. Product appears in 'Pending Approval'")
        print("4. Trendyol manually reviews (1-24 hours)")
        print("5. If approved → Product goes live")
        
        print("\n🔍 CHECK IN SELLER CENTER:")
        print("1. Go to: https://seller.trendyol.com")
        print("2. Products → Pending Approval")
        print("3. Search for: USB-CABLE-001")
        print("4. Or barcode: TEST_REAL_001")
        
    elif upload_response.status_code == 400:
        print(f"\n❌ VALIDATION ERROR (400)")
        try:
            error_data = upload_response.json()
            print("Errors:")
            for err in error_data.get('errors', []):
                print(f"- {err.get('key')}: {err.get('message')}")
        except:
            print(upload_response.text[:500])
            
    elif upload_response.status_code == 409:
        print(f"\n⚠️  CONFLICT (409) - Rate limit still active")
        print("Wait 15-30 more minutes")
        
    else:
        print(f"\n❓ UNEXPECTED: {upload_response.status_code}")
        print(f"Response: {upload_response.text[:500]}")
        
except Exception as e:
    print(f"\n❌ EXCEPTION: {e}")

print("\n" + "="*60)
print("IMPORTANT NOTES:")
print("="*60)
print("1. Products DON'T go live immediately")
print("2. Approval process takes 1-24 hours")
print("3. Generic brands approved faster")
print("4. Simple products approved faster")
print("5. Check 'Pending Approval' section")
print("="*60)

print("\n⏰ TIMELINE EXPECTATION:")
print("- 5-15 min: Batch processing")
print("- 1-24 hours: Manual approval")
print("- Then: Product goes live")
print("="*60)