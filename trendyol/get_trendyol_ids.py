 """
Holt korrekte Category und Brand IDs von Trendyol API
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

print("GETTING TRENDYOL CATEGORIES AND BRANDS")
print("="*60)

# 1. Brands abrufen
print("\n1. Available Brands:")
try:
    brands_url = f"{BASE_URL}/integration/product/brands"
    response = requests.get(brands_url, headers=headers, timeout=30)
    
    if response.status_code == 200:
        brands_data = response.json()
        brands = brands_data.get('brands', [])
        
        print(f"Found {len(brands)} brands")
        
        # FULLTECH suchen
        for brand in brands:
            name = brand.get('name', '')
            if 'FULLTECH' in name.upper():
                print(f"  [FOUND] {name}: ID {brand.get('id')}")
            
        # Erste 5 Marken anzeigen
        print("\nFirst 5 brands:")
        for brand in brands[:5]:
            print(f"  {brand.get('name')}: ID {brand.get('id')}")
            
    else:
        print(f"Error: {response.status_code}")
        print(response.text[:200])
        
except Exception as e:
    print(f"Exception: {e}")

# 2. Categories abrufen
print("\n2. Available Categories:")
try:
    categories_url = f"{BASE_URL}/integration/product/product-categories"
    response = requests.get(categories_url, headers=headers, timeout=30)
    
    if response.status_code == 200:
        categories_data = response.json()
        categories = categories_data.get('categories', [])
        
        print(f"Found {len(categories)} categories")
        
        # Elektronik Kategorien suchen
        elektronik_cats = []
        for cat in categories:
            name = cat.get('name', '')
            if 'ELEKTRONIK' in name.upper() or 'TELEFON' in name.upper():
                elektronik_cats.append(cat)
                
        print(f"\nFound {len(elektronik_cats)} Elektronik categories:")
        for cat in elektronik_cats[:10]:  # Erste 10
            print(f"  {cat.get('name')}: ID {cat.get('id')}")
            
        # Ladegerät/Kabel Kategorien
        print("\nCharger/Cable categories:")
        for cat in categories:
            name = cat.get('name', '').upper()
            if any(keyword in name for keyword in ['CHARGER', 'CABLE', 'KABLO', 'ADAPTER', 'USB']):
                print(f"  {cat.get('name')}: ID {cat.get('id')}")
                
    else:
        print(f"Error: {response.status_code}")
        print(response.text[:200])
        
except Exception as e:
    print(f"Exception: {e}")

# 3. Category Attributes für Elektronik
print("\n3. Category Attributes for Electronics:")
try:
    # Nehme erste Elektronik Kategorie
    if 'elektronik_cats' in locals() and elektronik_cats:
        first_cat_id = elektronik_cats[0].get('id')
        attrs_url = f"{BASE_URL}/integration/product/product-categories/{first_cat_id}/attributes"
        
        response = requests.get(attrs_url, headers=headers, timeout=30)
        
        if response.status_code == 200:
            attrs_data = response.json()
            attributes = attrs_data.get('categoryAttributes', [])
            
            print(f"Found {len(attributes)} attributes for category {first_cat_id}")
            
            # Pflicht-Attribute anzeigen
            required_attrs = [a for a in attributes if a.get('required')]
            print(f"\nRequired attributes ({len(required_attrs)}):")
            for attr in required_attrs[:10]:
                print(f"  {attr.get('name')} (ID: {attr.get('id')})")
                
        else:
            print(f"Error getting attributes: {response.status_code}")
            
except Exception as e:
    print(f"Exception: {e}")

print("\n" + "="*60)
print("NEXT STEPS:")
print("="*60)
print("1. Use correct Brand ID from above")
print("2. Use correct Category ID from above")
print("3. Include all required attributes")
print("4. Add shipmentAddressId and returningAddressId")
print("="*60)