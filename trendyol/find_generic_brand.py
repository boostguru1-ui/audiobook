"""
Findet Generic/No-Brand Marken bei Trendyol
"""

import requests
import base64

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

print("FINDING GENERIC/NO-BRAND BRANDS")
print("="*60)

# Brands abrufen
brands_url = f"{BASE_URL}/integration/product/brands"
response = requests.get(brands_url, headers=headers, timeout=30)

if response.status_code != 200:
    print(f"ERROR: Cannot get brands. Status: {response.status_code}")
    exit(1)

brands_data = response.json()
brands = brands_data.get('brands', [])

print(f"Found {len(brands)} total brands")
print()

# Generic/No-Brand Marken suchen
generic_keywords = [
    "GENERIC",
    "DİĞER",  # Türkisch: Other
    "MARKASIZ",  # No Brand
    "NO BRAND",
    "OTHER",
    "BELİRTİLMEMİŞ",  # Not Specified
    "BİLİNMEYEN",  # Unknown
    "STANDART",
    "GENEL",  # General
]

generic_brands = []

for brand in brands:
    name = brand.get('name', '').upper()
    brand_id = brand.get('id')
    
    for keyword in generic_keywords:
        if keyword in name:
            generic_brands.append({
                'id': brand_id,
                'name': brand.get('name'),
                'keyword': keyword
            })
            break

print(f"Found {len(generic_brands)} generic brands:")
print("-"*40)

for i, brand in enumerate(generic_brands[:10]):  # Erste 10 zeigen
    print(f"{i+1}. {brand['name']}")
    print(f"   ID: {brand['id']}")
    print(f"   Type: {brand['keyword']}")
    print()

if len(generic_brands) > 10:
    print(f"... and {len(generic_brands)-10} more generic brands")
    print()

# Empfehlung
if generic_brands:
    recommended = generic_brands[0]
    print("="*60)
    print("RECOMMENDATION:")
    print("="*60)
    print(f"Use brand: {recommended['name']}")
    print(f"Brand ID: {recommended['id']}")
    print()
    print("Test product with this brand:")
    print(f"brandId: {recommended['id']}")
    print("="*60)
    
    # Test-Produkt mit Generic Brand
    test_product = {
        "items": [{
            "barcode": "TEST_GENERIC_001",
            "title": "TEST WITH GENERIC BRAND",
            "productMainId": "GEN-TEST-001",
            "brandId": recommended['id'],
            "categoryId": 1071,
            "quantity": 1,
            "stockCode": "GEN-TEST-001",
            "description": "Test product with generic brand. Short description for testing.",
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
    
    print("\nTest product JSON snippet:")
    print(f"\"brandId\": {recommended['id']},")
    print(f"\"description\": \"{test_product['items'][0]['description']}\"")
    
else:
    print("="*60)
    print("NO GENERIC BRANDS FOUND")
    print("="*60)
    print("Alternative solutions:")
    print("1. Use first available brand: {brands[0].get('name')} (ID: {brands[0].get('id')})")
    print("2. Contact Trendyol to register FULLTECH brand")
    print("3. Try Stage API which may have more brands")
    print("="*60)

print("\nNote: Wait 15-30 minutes before next upload (rate limit)")