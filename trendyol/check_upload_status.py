"""
Direkter Check was mit den Uploads passiert ist
"""

import requests
import base64
import json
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

print("UPLOAD STATUS CHECK")
print("="*60)

# Test 1: API Connection
print("1. Testing API connection...")
test_url = f"{BASE_URL}/integration/sellers/{SELLER_ID}/addresses"
response = requests.get(test_url, headers=headers, timeout=30)
print(f"   Status: {response.status_code}")
print(f"   OK: {response.ok}")

if response.status_code != 200:
    print(f"   ERROR: Cannot connect to API")
    exit(1)

# Test 2: Try ALL possible batch endpoints
print("\n2. Trying ALL batch endpoints...")

endpoints = [
    # Product Batches
    f"{BASE_URL}/integration/product/sellers/{SELLER_ID}/products/batch-requests",
    f"{BASE_URL}/integration/product/sellers/{SELLER_ID}/batch-requests",
    
    # General Batches
    f"{BASE_URL}/integration/sellers/{SELLER_ID}/batch-requests",
    f"{BASE_URL}/integration/sellers/{SELLER_ID}/products/batches",
    
    # Alternative endpoints
    f"{BASE_URL}/integration/sellers/{SELLER_ID}/requests",
    f"{BASE_URL}/sellers/{SELLER_ID}/batch-requests",
]

found_batches = False

for i, endpoint in enumerate(endpoints):
    print(f"\n   Endpoint {i+1}: {endpoint}")
    
    try:
        response = requests.get(endpoint, headers=headers, timeout=30)
        print(f"      Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            
            if isinstance(data, list):
                print(f"      Found {len(data)} items")
                if data:
                    print(f"      First item keys: {list(data[0].keys())}")
                    found_batches = True
                    break
            elif isinstance(data, dict):
                print(f"      Dict response, keys: {list(data.keys())}")
                if 'items' in data or 'batches' in data:
                    found_batches = True
                    break
            else:
                print(f"      Response type: {type(data)}")
                
        elif response.status_code == 404:
            print(f"      404 - Not found (wrong endpoint)")
        elif response.status_code == 403:
            print(f"      403 - Forbidden (no permission)")
        else:
            print(f"      Unexpected status")
            
    except Exception as e:
        print(f"      Exception: {e}")

# Test 3: Try to upload a simple test to see what happens
print("\n3. Testing if we can upload...")

# Sehr einfaches Test-Produkt
simple_product = {
    "items": [{
        "barcode": "QUICK_TEST_001",
        "title": "QUICK TEST",
        "productMainId": "QT001",
        "brandId": 1010087,
        "categoryId": 1071,
        "quantity": 1,
        "stockCode": "QT001",
        "description": "Quick test",
        "currencyType": "TRY",
        "listPrice": 10.0,
        "salePrice": 9.0,
        "vatRate": 20,
        "cargoCompanyId": 10,
        "dimensionalWeight": 0.1,
        "images": [{"url": "https://via.placeholder.com/1200x1800"}],
        "attributes": [
            {"attributeId": 47, "customAttributeValue": "Black"},
            {"attributeId": 3, "attributeValueId": 998}
        ]
    }]
}

upload_url = f"{BASE_URL}/integration/product/sellers/{SELLER_ID}/products"

print(f"   Upload URL: {upload_url}")
print(f"   Barcode: {simple_product['items'][0]['barcode']}")

response = requests.post(upload_url, headers=headers, json=simple_product, timeout=30)
print(f"   Upload Status: {response.status_code}")

if response.status_code == 200:
    result = response.json()
    print(f"   SUCCESS! Batch ID: {result.get('batchRequestId')}")
    print(f"   This means API accepts uploads")
    
elif response.status_code == 400:
    print(f"   BAD REQUEST (400)")
    try:
        error_data = response.json()
        print(f"   Error key: {error_data.get('errors', [{}])[0].get('key')}")
        print(f"   Message: {error_data.get('errors', [{}])[0].get('message')}")
    except:
        print(f"   Response: {response.text[:200]}")
    
elif response.status_code == 409:
    print(f"   CONFLICT (409) - Rate limit active")
    print(f"   Wait 15-30 minutes")
    
else:
    print(f"   UNEXPECTED: {response.status_code}")
    print(f"   Response: {response.text[:200]}")

print("\n" + "="*60)
print("ANALYSIS:")
print("="*60)

if found_batches:
    print("✅ Batches found in API")
    print("   Your uploads are being processed")
    print("   Check Seller Center: Products → Pending Approval")
else:
    print("❌ No batches found")
    print("   Possible reasons:")
    print("   1. Rate limit active (wait 15-30 min)")
    print("   2. Uploads failed immediately")
    print("   3. Wrong API endpoints")
    print("   4. Check Seller Center directly")

print("\n" + "="*60)
print("RECOMMENDATIONS:")
print("="*60)
print("1. Wait 15-30 minutes (rate limit)")
print("2. Check Seller Center DIRECTLY:")
print("   https://seller.trendyol.com")
print("   Login and check ALL sections:")
print("   - Products → All Products")
print("   - Products → Pending Approval")
print("   - Products → Rejected")
print("   - Products → Drafts")
print("3. Search for barcodes:")
print("   - TEST1234567890 (first test)")
print("   - TEST_REAL_001 (USB cable)")
print("   - QUICK_TEST_001 (just now)")
print("="*60)