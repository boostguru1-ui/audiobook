"""
Korrigierter Produkt-Upload Test mit richtiger Category ID
"""

import requests
import base64
import json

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

print("CORRECTED TRENDYOL UPLOAD TEST")
print("="*60)

# Korrigiertes Test-Produkt
# Category ID: 1071 (Elektronik)
# Brand ID: Verwende eine existierende Marke (z.B. erste verfügbare)
test_product = {
    "items": [{
        "barcode": "TEST1234567890",
        "title": "TEST PRODUCT - DO NOT BUY",
        "productMainId": "TEST-001",
        "brandId": 2820731,  # Erste verfügbare Marke von API
        "categoryId": 1071,  # Korrekte Elektronik Kategorie
        "quantity": 1,
        "stockCode": "TEST-001",
        "description": "THIS IS A TEST PRODUCT FOR API INTEGRATION - PLEASE DO NOT BUY",
        "currencyType": "TRY",
        "listPrice": 150.0,
        "salePrice": 100.0,
        "vatRate": 18,
        "cargoCompanyId": 10,  # Trendyol Express
        "dimensionalWeight": 0.1,
        "images": [{
            "url": "https://via.placeholder.com/1200x1800/FF0000/FFFFFF?text=TEST"
        }],
        "attributes": [
            {
                "attributeId": 47,  # Color
                "customAttributeValue": "Red"
            },
            {
                "attributeId": 3,  # Condition
                "attributeValueId": 998  # New
            }
        ]
    }]
}

print("Test product:")
print(f"Category ID: {test_product['items'][0]['categoryId']} (Elektronik)")
print(f"Brand ID: {test_product['items'][0]['brandId']}")
print(f"Barcode: {test_product['items'][0]['barcode']}")
print()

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
        print(f"SUCCESS! Product uploaded.")
        print(f"Batch Request ID: {batch_id}")
        print("\nIMPORTANT: This test product must be deleted manually!")
        print("Go to Seller Center and delete product with barcode: TEST1234567890")
        
    elif upload_response.status_code == 400:
        print("ERROR: Bad Request (400)")
        print("Response body:")
        # Versuche JSON zu parsen
        try:
            error_data = upload_response.json()
            print(json.dumps(error_data, indent=2))
        except:
            # Falls nicht JSON, zeige Text
            print(upload_response.text[:1000])
        
    elif upload_response.status_code == 401:
        print("ERROR: Unauthorized (401)")
        print("Check API credentials")
        
    elif upload_response.status_code == 403:
        print("ERROR: Forbidden (403)")
        print("IP may not be whitelisted or missing permissions")
        
    else:
        print(f"ERROR: Status {upload_response.status_code}")
        print(f"Response: {upload_response.text[:500]}")
        
except Exception as e:
    print(f"EXCEPTION: {e}")

print("\n" + "="*60)
print("TEST COMPLETED")
print("="*60)
print("\nIf 400 error, check:")
print("1. Brand ID must be registered with Trendyol")
print("2. Category attributes may be required")
print("3. shipmentAddressId and returningAddressId may be required")
print("="*60)