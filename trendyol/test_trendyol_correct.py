"""
Korrektes Trendyol API Test-Skript gemäß Dokumentation
"""

import requests
import base64
import json

# API Credentials
SELLER_ID = "1151288"
API_KEY = "8U4j0T0sApYRzEujrWBe"
API_SECRET = "Ewpp9UgsKkKd0MOvcVdy"
BASE_URL = "https://apigw.trendyol.com"  # Live API

# Basic Auth Token erstellen
def create_auth_token():
    credentials = f"{API_KEY}:{API_SECRET}"
    encoded = base64.b64encode(credentials.encode()).decode()
    return f"Basic {encoded}"

def test_authentication():
    """Testet die Authentifizierung."""
    print("="*60)
    print("TRENDYOL AUTHENTICATION TEST")
    print("="*60)
    
    auth_token = create_auth_token()
    print(f"Auth Token: {auth_token[:30]}...")
    
    # Headers
    headers = {
        'Content-Type': 'application/json',
        'User-Agent': 'ProductUploader/1.0',
        'Authorization': auth_token
    }
    
    # Test: Get Addresses (benötigt Auth)
    url = f"{BASE_URL}/integration/sellers/{SELLER_ID}/addresses"
    print(f"\nTesting: {url}")
    
    try:
        response = requests.get(url, headers=headers, timeout=30)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"SUCCESS! Found {len(data)} addresses")
            
            # Adressen anzeigen
            for i, addr in enumerate(data):
                if i >= 3:  # Nur erste 3 zeigen
                    break
                print(f"  - {addr.get('addressType')}: ID {addr.get('id')}")
                if addr.get('addressType') == 'SHIPMENT':
                    print(f"    Shipment Address ID: {addr.get('id')}")
                elif addr.get('addressType') == 'RETURN':
                    print(f"    Return Address ID: {addr.get('id')}")
            
            return True
            
        elif response.status_code == 401:
            print("ERROR: Authentication failed (401 Unauthorized)")
            print("Check API Key and Secret")
            print(f"Response: {response.text[:200]}")
            
        elif response.status_code == 403:
            print("ERROR: Access forbidden (403)")
            print("Possible reasons:")
            print("1. IP not whitelisted")
            print("2. API permissions missing")
            print("3. Seller account not fully setup")
            print(f"Response: {response.text[:500]}")
            
        else:
            print(f"ERROR: Status {response.status_code}")
            print(f"Response: {response.text[:500]}")
            
    except Exception as e:
        print(f"EXCEPTION: {e}")
    
    return False

def test_product_creation():
    """Testet die Produkterstellung mit einem einfachen Test."""
    print("\n" + "="*60)
    print("PRODUCT CREATION TEST")
    print("="*60)
    
    auth_token = create_auth_token()
    headers = {
        'Content-Type': 'application/json',
        'User-Agent': 'ProductUploader/1.0',
        'Authorization': auth_token
    }
    
    # Einfaches Test-Produkt
    test_product = {
        "items": [{
            "barcode": "TEST1234567890",
            "title": "TEST PRODUCT - DO NOT BUY",
            "productMainId": "TEST-001",
            "brandId": 1791,  # FULLTECH
            "categoryId": 411,  # Elektronik
            "quantity": 1,
            "stockCode": "TEST-001",
            "description": "THIS IS A TEST PRODUCT FOR API INTEGRATION - PLEASE DO NOT BUY",
            "currencyType": "TRY",
            "listPrice": 100.0,
            "salePrice": 90.0,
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
    
    url = f"{BASE_URL}/integration/product/sellers/{SELLER_ID}/products"
    print(f"Testing product creation: {url}")
    print(f"Test barcode: {test_product['items'][0]['barcode']}")
    
    try:
        response = requests.post(
            url,
            headers=headers,
            json=test_product,
            timeout=30
        )
        
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"SUCCESS! Product created")
            print(f"Batch Request ID: {data.get('batchRequestId')}")
            print("\nIMPORTANT: This test product must be deleted manually from Seller Center!")
            
        elif response.status_code == 400:
            print("ERROR: Bad request (400)")
            print("Possible issues:")
            print("1. Invalid category/brand ID")
            print("2. Missing required fields")
            print("3. Invalid data format")
            print(f"Response: {response.text[:500]}")
            
        elif response.status_code == 401:
            print("ERROR: Authentication failed")
            
        else:
            print(f"ERROR: Status {response.status_code}")
            print(f"Response: {response.text[:500]}")
            
    except Exception as e:
        print(f"EXCEPTION: {e}")

def main():
    """Hauptfunktion."""
    print("TRENDYOL API INTEGRATION TEST")
    print("Using LIVE API (be careful!)")
    print()
    
    # Erste Authentifizierung testen
    auth_success = test_authentication()
    
    if auth_success:
        print("\n" + "="*60)
        print("AUTHENTICATION SUCCESSFUL!")
        print("="*60)
        
        # Frage nach Produkttest
        response = input("\nDo you want to test product creation? (yes/no): ")
        if response.lower() in ['yes', 'y', 'ja', 'j']:
            test_product_creation()
        else:
            print("\nTest completed. Authentication works!")
    else:
        print("\n" + "="*60)
        print("AUTHENTICATION FAILED")
        print("="*60)
        print("\nNext steps:")
        print("1. Check API Key and Secret")
        print("2. Ensure seller account is active")
        print("3. Contact Trendyol support if needed")
        print("4. Try with Stage API first")
    
    print("\n" + "="*60)
    print("TEST COMPLETED")
    print("="*60)

if __name__ == "__main__":
    main()