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

print("SIMPLE API TEST")
print("="*60)

# Test 1: API Connection
print("1. Testing API connection...")
test_url = f"{BASE_URL}/integration/sellers/{SELLER_ID}/addresses"
response = requests.get(test_url, headers=headers, timeout=30)
print(f"   Status: {response.status_code}")
print(f"   OK: {response.ok}")

# Test 2: Try to create product
print("\n2. Trying to create test product...")

# Neues Test-Produkt mit neuem Barcode
test_product = {
    "items": [{
        "barcode": "TEST_NEW_123456",
        "title": "NEW TEST PRODUCT",
        "productMainId": "NEW-TEST-001",
        "brandId": 2820731,
        "categoryId": 1071,
        "quantity": 1,
        "stockCode": "NEW-TEST-001",
        "description": "NEW API TEST",
        "currencyType": "TRY",
        "listPrice": 100.0,
        "salePrice": 90.0,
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

print(f"   URL: {upload_url}")
print(f"   Barcode: {test_product['items'][0]['barcode']}")

upload_response = requests.post(
    upload_url,
    headers=headers,
    json=test_product,
    timeout=30
)

print(f"   Upload Status: {upload_response.status_code}")

if upload_response.status_code == 200:
    result = upload_response.json()
    print(f"\n   SUCCESS!")
    print(f"   Batch Request ID: {result.get('batchRequestId')}")
    
elif upload_response.status_code == 400:
    print(f"\n   BAD REQUEST (400). Response:")
    try:
        error_data = upload_response.json()
        print(json.dumps(error_data, indent=2))
    except:
        print(upload_response.text)
        
elif upload_response.status_code == 409:
    print(f"\n   CONFLICT (409) - Product may already exist")
    print(f"   This means previous upload was successful!")
    
else:
    print(f"\n   UNEXPECTED STATUS: {upload_response.status_code}")
    print(f"   Response: {upload_response.text[:500]}")

print("\n" + "="*60)
print("ANALYSIS:")
print("="*60)

if upload_response.status_code == 200:
    print("UPLOAD SUCCESSFUL (200)")
    print("Product was accepted by API")
    print("It may take time to appear in Seller Center")
    print("Check: Products > Pending Approval")
    
elif upload_response.status_code == 409:
    print("PRODUCT ALREADY EXISTS (409)")
    print("Previous upload was successful!")
    print("Product should be in Seller Center")
    
elif upload_response.status_code == 400:
    print("VALIDATION ERRORS (400)")
    print("Fix errors shown above")
    
else:
    print(f"UNKNOWN STATUS: {upload_response.status_code}")

print("\n" + "="*60)
print("NEXT STEPS:")
print("="*60)
print("1. Wait 15-30 minutes")
print("2. Check ALL sections in Seller Center")
print("3. Search for barcode: TEST_NEW_123456")
print("4. Try Stage environment if issues continue")
print("="*60)