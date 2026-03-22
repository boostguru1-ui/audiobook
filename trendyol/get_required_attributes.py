"""
Holt Pflichtattribute für Trendyol Kategorien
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

print("TRENDYOL REQUIRED ATTRIBUTES CHECK")
print("="*60)

# 1. Alle Kategorien holen
print("1. Getting all categories...")
categories_url = f"{BASE_URL}/integration/product/product-categories"

response = requests.get(categories_url, headers=headers, timeout=30)

if response.status_code != 200:
    print(f"ERROR: Cannot get categories. Status: {response.status_code}")
    exit(1)

categories = response.json().get('categories', [])
print(f"Found {len(categories)} categories")

# 2. Elektronik Kategorien finden
electronics_categories = []
for cat in categories:
    name = cat.get('name', '')
    if 'ELEKTRONIK' in name.upper() or 'TELEFON' in name.upper():
        electronics_categories.append(cat)

print(f"\nFound {len(electronics_categories)} electronics categories:")
for cat in electronics_categories[:5]:  # Erste 5
    print(f"  - {cat.get('name')} (ID: {cat.get('id')})")

if not electronics_categories:
    print("No electronics categories found!")
    exit(1)

# 3. Attribute für erste Elektronik Kategorie holen
first_electronics_id = electronics_categories[0].get('id')
first_electronics_name = electronics_categories[0].get('name')

print(f"\n2. Getting attributes for: {first_electronics_name} (ID: {first_electronics_id})")

attributes_url = f"{BASE_URL}/integration/product/product-categories/{first_electronics_id}/attributes"

response = requests.get(attributes_url, headers=headers, timeout=30)

if response.status_code != 200:
    print(f"ERROR: Cannot get attributes. Status: {response.status_code}")
    print(f"Response: {response.text[:200]}")
    
    # Versuche alternativen Endpoint
    print("\nTrying alternative endpoint...")
    alt_url = f"{BASE_URL}/integration/product/categories/{first_electronics_id}/attributes"
    response = requests.get(alt_url, headers=headers, timeout=30)
    
    if response.status_code != 200:
        print(f"Alternative also failed: {response.status_code}")
        exit(1)

attributes_data = response.json()

# Unterschiedliche Response-Formate handhaben
if 'categoryAttributes' in attributes_data:
    attributes = attributes_data['categoryAttributes']
elif isinstance(attributes_data, list):
    attributes = attributes_data
else:
    print(f"Unexpected response format: {type(attributes_data)}")
    print(f"Keys: {list(attributes_data.keys())}")
    attributes = []

print(f"Found {len(attributes)} total attributes")

# 4. Pflichtattribute finden
required_attributes = []
optional_attributes = []

for attr in attributes:
    attr_name = attr.get('name', 'Unnamed')
    attr_id = attr.get('id')
    required = attr.get('required', False)
    allow_custom = attr.get('allowCustom', False)
    
    # Mögliche Werte
    values = []
    if 'attributeValues' in attr:
        for val in attr['attributeValues']:
            values.append(f"{val.get('name')} (ID: {val.get('id')})")
    
    attr_info = {
        'id': attr_id,
        'name': attr_name,
        'required': required,
        'allow_custom': allow_custom,
        'values': values[:3],  # Erste 3 Werte
        'total_values': len(values)
    }
    
    if required:
        required_attributes.append(attr_info)
    else:
        optional_attributes.append(attr_info)

print(f"\n3. REQUIRED ATTRIBUTES ({len(required_attributes)}):")
print("-"*60)

for i, attr in enumerate(required_attributes):
    print(f"{i+1}. {attr['name']} (ID: {attr['id']})")
    print(f"   Custom allowed: {attr['allow_custom']}")
    
    if attr['values']:
        print(f"   Possible values: {', '.join(attr['values'])}")
        if attr['total_values'] > 3:
            print(f"   ... and {attr['total_values']-3} more")
    print()

print(f"\n4. OPTIONAL ATTRIBUTES ({len(optional_attributes)}):")
print("Showing first 10...")
print("-"*60)

for i, attr in enumerate(optional_attributes[:10]):
    print(f"{i+1}. {attr['name']} (ID: {attr['id']})")
    if attr['values']:
        print(f"   Values: {', '.join(attr['values'][:2])}")
        if attr['total_values'] > 2:
            print(f"   ... and {attr['total_values']-2} more")
    print()

# 5. Empfehlungen für Produkt-Upload
print("="*60)
print("RECOMMENDATIONS FOR PRODUCT UPLOAD:")
print("="*60)

print("\nMUST HAVE (required attributes):")
for attr in required_attributes:
    print(f"- {attr['name']} (ID: {attr['id']})")
    
print("\nRECOMMENDED (important optional):")
important_optional = ['Color', 'Warranty', 'Compatibility', 'Power', 'Length']
for attr_name in important_optional:
    for attr in optional_attributes:
        if attr_name.upper() in attr['name'].upper():
            print(f"- {attr['name']} (ID: {attr['id']})")
            break

print("\n" + "="*60)
print("EXAMPLE PRODUCT WITH ALL REQUIRED ATTRIBUTES:")
print("="*60)

print('''{
    "items": [{
        "barcode": "EXAMPLE123",
        "title": "Example Product",
        "productMainId": "EXAMPLE-001",
        "brandId": 1010087,
        "categoryId": %s,
        "quantity": 10,
        "stockCode": "EXAMPLE-001",
        "description": "Example description",
        "currencyType": "TRY",
        "listPrice": 100.0,
        "salePrice": 90.0,
        "vatRate": 20,
        "cargoCompanyId": 10,
        "dimensionalWeight": 0.1,
        "images": [{"url": "https://example.com/image.jpg"}],
        "attributes": [''' % first_electronics_id)

for i, attr in enumerate(required_attributes):
    if attr['allow_custom']:
        print(f'''            {{
                "attributeId": {attr['id']},
                "customAttributeValue": "Example Value"
            }},''') 
    elif attr['values']:
        # Nimm ersten Wert
        print(f'''            {{
                "attributeId": {attr['id']},
                "attributeValueId": 123  # Replace with actual ID
            }},''')
    else:
        print(f'''            {{
                "attributeId": {attr['id']},
                "attributeValueId": 998  # Default for New
            }},''')

print('''        ]
    }]
}''')

print("\n" + "="*60)
print("NEXT STEPS:")
print("="*60)
print("1. Use these attribute IDs in your product uploads")
print("2. For each category, check required attributes")
print("3. Update marketplace_uploader.py with correct attributes")
print("="*60)