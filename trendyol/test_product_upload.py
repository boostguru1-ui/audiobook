1"""
Einfacher Produkt-Upload Test für Trendyol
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

# Headers
headers = {
    'Content-Type': 'application/json',
    'User-Agent': 'ProductUploader/1.0',
    'Authorization': create_auth_token()
}

print("TRENDYOL PRODUCT UPLOAD TEST")
print("="*60)

# 1. Adressen abrufen (um IDs zu bekommen)
print("1. Getting addresses...")
addresses_url = f"{BASE_URL}/integration/sellers/{SELLER_ID}/addresses"
address_response = requests.get(addresses_url, headers=headers, timeout=30)

if address_response.status_code != 200:
    print(f"ERROR: Cannot get addresses. Status: {address_response.status_code}")
    exit(1)

addresses = address_response.json()
print(f"Found {len(addresses)} addresses")

# Shipment und Return Address IDs finden
shipment_id = None
return_id = None

print("Addresses:")
for addr in addresses:
    print(f"  - {addr}")
    # Versuche, die ID zu extrahieren (könnte String oder Dict sein)
    if isinstance(addr, dict):
        addr_type = addr.get('addressType', '')
        if addr_type == 'SHIPMENT':
            shipment_id = addr.get('id')
            print(f"    Shipment Address ID: {shipment_id}")
        elif addr_type == 'RETURN':
            return_id = addr.get('id')
            print(f"    Return Address ID: {return_id}")
    elif isinstance(addr, str) and 'SHIPMENT' in addr.upper():
        # Versuche ID aus String zu extrahieren
        import re
        match = re.search(r'ID[\s:]*([0-9]+)', addr)
        if match:
            shipment_id = match.group(1)
            print(f"    Shipment Address ID (extracted): {shipment_id}")
    elif isinstance(addr, str) and 'RETURN' in addr.upper():
        import re
        match = re.search(r'ID[\s:]*([0-9]+)', addr)
        if match:
            return_id = match.group(1)
            print(f"    Return Address ID (extracted): {return_id}")

if not shipment_id or not return_id:
    print("WARNING: Shipment or Return address not found!")
    print("Please configure addresses in Seller Center first.")

# 2. Test-Produkt erstellen
print("\n2. Creating test product...")

test_product = {
    "items": [{
        "barcode": "TEST1234567890",
        "title": "TEST PRODUCT - DO NOT BUY",
        "productMainId": "TEST-001",
        "brandId": 1791,  # FULLTECH
        "categoryId": 411,  # Elektronik > Telefon Aksesuarları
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
            "url": "https://via.placeholder.com/1200x1800/FF0000/FFFFFF?text=TEST+PRODUCT"
        }],
        "attributes": [
            {
                "attributeId": 47,  # Color
                "customAttributeValue": "Red"
            },
            {
                "attributeId": 3,  # Condition
                "attributeValueId": 998  # New
            },
            {
                "attributeId": 338,  # Garanti Süresi
                "attributeValueId": 6980  # 24 Ay
            }
        ]
    }]
}

# 3. Produkt hochladen
print("3. Uploading product...")
upload_url = f"{BASE_URL}/integration/product/sellers/{SELLER_ID}/products"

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
    
    # Batch Status prüfen
    print("\n4. Checking batch status...")
    batch_url = f"{BASE_URL}/integration/product/sellers/{SELLER_ID}/products/batch-requests/{batch_id}"
    batch_response = requests.get(batch_url, headers=headers, timeout=30)
    
    if batch_response.status_code == 200:
        batch_data = batch_response.json()
        print(f"Batch Status: {batch_data.get('status')}")
        print(f"Created Date: {batch_data.get('createdDate')}")
        print(f"Item Count: {batch_data.get('itemCount')}")
        
        # Items anzeigen
        items = batch_data.get('items', [])
        if items:
            print(f"\nFirst item status: {items[0].get('status')}")
            print(f"Message: {items[0].get('message')}")
    
elif upload_response.status_code == 400:
    print("ERROR: Bad Request (400)")
    print("Response:")
    try:
        error_data = upload_response.json()
        print(json.dumps(error_data, indent=2, ensure_ascii=False))
    except:
        print(upload_response.text[:500])
    
elif upload_response.status_code == 401:
    print("ERROR: Unauthorized (401)")
    print("Check API credentials")
    
elif upload_response.status_code == 403:
    print("ERROR: Forbidden (403)")
    print("IP may not be whitelisted or missing permissions")
    
else:
    print(f"ERROR: Status {upload_response.status_code}")
    print(f"Response: {upload_response.text[:500]}")

print("\n" + "="*60)
print("TEST COMPLETED")
print("="*60)
print("\nNext steps:")
print("1. Check Seller Center: https://seller.trendyol.com")
print("2. Delete test product if successful")
print("3. Test with real products from your PDF")
print("="*60)