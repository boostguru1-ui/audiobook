 """
Finaler korrekter Produkt-Upload Test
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

print("FINAL TRENDYOL UPLOAD TEST")
print("="*60)

# Korrigiertes Test-Produkt mit allen Fixes
test_product = {
    "items": [{
        "barcode": "TEST1234567890",
        "title": "TEST PRODUCT - DO NOT BUY",
        "productMainId": "TEST-001",
        "brandId": 2820731,  # Existierende Marke
        "categoryId": 1071,  # Elektronik
        "quantity": 1,
        "stockCode": "TEST-001",
        "description": "THIS IS A TEST PRODUCT FOR API INTEGRATION - PLEASE DO NOT BUY",
        "currencyType": "TRY",
        "listPrice": 150.0,
        "salePrice": 100.0,
        "vatRate": 20,  # KORREKTUR: 20 statt 18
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

print("Test product details:")
print(f"- Category ID: {test_product['items'][0]['categoryId']} (Elektronik)")
print(f"- Brand ID: {test_product['items'][0]['brandId']}")
print(f"- VAT Rate: {test_product['items'][0]['vatRate']}% (corrected)")
print(f"- Barcode: {test_product['items'][0]['barcode']}")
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
        print(f"\n✅ SUCCESS! Product uploaded successfully!")
        print(f"Batch Request ID: {batch_id}")
        print("\n⚠️ IMPORTANT: This test product must be deleted manually!")
        print("Go to Seller Center: https://seller.trendyol.com")
        print("Delete product with barcode: TEST1234567890")
        
        # Batch Status prüfen
        print("\nChecking batch status...")
        batch_url = f"{BASE_URL}/integration/product/sellers/{SELLER_ID}/products/batch-requests/{batch_id}"
        batch_response = requests.get(batch_url, headers=headers, timeout=30)
        
        if batch_response.status_code == 200:
            batch_data = batch_response.json()
            print(f"Batch Status: {batch_data.get('status')}")
            print(f"Created Date: {batch_data.get('createdDate')}")
            
    elif upload_response.status_code == 400:
        print(f"\n❌ ERROR: Bad Request (400)")
        print("Response:")
        try:
            error_data = upload_response.json()
            print(json.dumps(error_data, indent=2, ensure_ascii=False))
            
            # Spezifische Fehler analysieren
            errors = error_data.get('errors', [])
            if errors:
                print("\nSpecific errors:")
                for err in errors:
                    print(f"- {err.get('key')}: {err.get('message')}")
                    
        except Exception as e:
            print(f"Could not parse JSON: {e}")
            print(upload_response.text[:1000])
        
    elif upload_response.status_code == 401:
        print(f"\n❌ ERROR: Unauthorized (401)")
        print("Check API credentials")
        
    elif upload_response.status_code == 403:
        print(f"\n❌ ERROR: Forbidden (403)")
        print("IP may not be whitelisted or missing permissions")
        
    else:
        print(f"\n❌ ERROR: Status {upload_response.status_code}")
        print(f"Response: {upload_response.text[:500]}")
        
except Exception as e:
    print(f"\n❌ EXCEPTION: {e}")

print("\n" + "="*60)
print("TEST COMPLETED")
print("="*60)
print("\nNext steps:")
print("1. If success: Check Seller Center for test product")
print("2. If 400: Fix specific errors from response")
print("3. Register FULLTECH as brand with Trendyol")
print("4. Test with real products from PDF")
print("="*60)