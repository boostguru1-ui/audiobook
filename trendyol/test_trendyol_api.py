"""
Trendyol API Test-Skript
Testet die Verbindung und Upload-Funktionalität mit Stage API.
"""

import requests
import json
import logging
from config import config

# Logging konfigurieren
logging.basicConfig(level=logging.INFO, format='%(message)s')
logger = logging.getLogger(__name__)

def test_api_connection():
    """Testet die API-Verbindung."""
    print("="*60)
    print("TRENDYOL API CONNECTION TEST")
    print("="*60)
    
    # API Credentials
    seller_id = config.trendyol_seller_id
    api_key = config.trendyol_api_key
    api_secret = config.trendyol_api_secret
    base_url = config.trendyol_base_url
    
    print(f"Seller ID: {seller_id}")
    print(f"API Key: {'*'*10}{api_key[-4:] if api_key else 'N/A'}")
    print(f"API Secret: {'*'*10}{api_secret[-4:] if api_secret else 'N/A'}")
    print(f"Base URL: {base_url}")
    print()
    
    # Test 1: Brands API (öffentlicher Endpoint)
    print("Test 1: Brands API (öffentlich)...")
    try:
        brands_url = f"{base_url}/integration/product/brands"
        response = requests.get(brands_url, timeout=10)
        
        if response.status_code == 200:
            brands_data = response.json()
            print(f"  [OK] Erfolg! {len(brands_data.get('brands', []))} Marken gefunden")
            
            # FULLTECH Marke suchen
            for brand in brands_data.get('brands', [])[:5]:
                if 'FULLTECH' in brand.get('name', '').upper():
                    print(f"  [OK] FULLTECH gefunden: ID {brand.get('id')}")
                    break
        else:
            print(f"  [FAIL] Fehler: Status {response.status_code}")
            print(f"  Response: {response.text[:200]}")
            
    except Exception as e:
        print(f"  [FAIL] Exception: {e}")
    
    # Test 2: Categories API
    print("\nTest 2: Categories API...")
    try:
        categories_url = f"{base_url}/integration/product/product-categories"
        response = requests.get(categories_url, timeout=10)
        
        if response.status_code == 200:
            categories_data = response.json()
            print(f"  [OK] Erfolg! Kategorien verfügbar")
            
            # Elektronik Kategorien suchen
            elektronik_cats = []
            for cat in categories_data.get('categories', [])[:10]:
                if 'Elektronik' in cat.get('name', ''):
                    elektronik_cats.append(f"{cat.get('name')} (ID: {cat.get('id')})")
            
            if elektronik_cats:
                print(f"  [OK] Elektronik Kategorien: {', '.join(elektronik_cats[:3])}")
            
        else:
            print(f"  [FAIL] Fehler: Status {response.status_code}")
            
    except Exception as e:
        print(f"  [FAIL] Exception: {e}")
    
    # Test 3: Authentication Test (mit Seller API)
    print("\nTest 3: Authentication Test (Seller API)...")
    try:
        # Addresses API benötigt Auth
        addresses_url = f"{base_url}/integration/sellers/{seller_id}/addresses"
        
        # Basic Auth Header
        auth = (api_key, api_secret) if api_key and api_secret else None
        
        headers = {
            'Content-Type': 'application/json',
            'User-Agent': 'ProductUploader/1.0'
        }
        
        response = requests.get(addresses_url, headers=headers, auth=auth, timeout=10)
        
        if response.status_code == 200:
            addresses_data = response.json()
            print(f"  [OK] Authentication erfolgreich!")
            print(f"  [OK] {len(addresses_data)} Adressen verfügbar")
            
            # Adressen anzeigen
            for addr in addresses_data[:3]:
                print(f"    - {addr.get('addressType')}: {addr.get('id')}")
                
            # Wichtige Adress-IDs speichern
            shipment_addresses = [a for a in addresses_data if a.get('addressType') == 'SHIPMENT']
            return_addresses = [a for a in addresses_data if a.get('addressType') == 'RETURN']
            
            if shipment_addresses:
                print(f"  [OK] Shipment Address ID: {shipment_addresses[0].get('id')}")
                # In config speichern
                config.trendyol_shipment_address_id = shipment_addresses[0].get('id')
                
            if return_addresses:
                print(f"  [OK] Return Address ID: {return_addresses[0].get('id')}")
                config.trendyol_return_address_id = return_addresses[0].get('id')
                
        elif response.status_code == 401:
            print(f"  [FAIL] Authentication fehlgeschlagen (401 Unauthorized)")
            print(f"  Prüfen Sie API Key/Secret")
        else:
            print(f"  [FAIL] Fehler: Status {response.status_code}")
            print(f"  Response: {response.text[:200]}")
            
    except Exception as e:
        print(f"  [FAIL] Exception: {e}")
    
    print("\n" + "="*60)
    print("NÄCHSTE SCHRITTE:")
    print("="*60)
    print("1. Wenn alle Tests ✓: Produkt-Upload testen")
    print("2. Adress-IDs in config.py speichern")
    print("3. Test-Produkt hochladen")
    print("="*60)

def test_product_upload():
    """Testet den Produkt-Upload mit einem Test-Produkt."""
    print("\n" + "="*60)
    print("TRENDYOL PRODUCT UPLOAD TEST")
    print("="*60)
    
    from marketplace_uploader import TrendyolUploader
    
    # Test-Produkt erstellen
    test_product = {
        "model": "TEST-FH7",
        "brand": "FULLTECH",
        "title": "TEST - FULLTECH FH7 Ladegerät",
        "description": "TEST PRODUKT - BITTE NICHT KAUFEN - Nur für API Tests",
        "purchase_price_usd": 45.0,
        "sale_price_try": 100.0,  # Günstig für Test
        "list_price_try": 120.0,
        "quantity": 1,  # Nur 1 Stück für Test
        "barcode": "TEST_BARCODE_123",
        "stock_code": "TEST-FH7",
        "images": [
            {"url": "https://via.placeholder.com/1200x1800/FF0000/FFFFFF?text=TEST+PRODUCT"}
        ],
        "html_description": "<h3>TEST PRODUKT</h3><p>Nur für API Tests - BITTE NICHT KAUFEN</p>",
        "weight": 0.1,
        "color": "Rot",
        "compatibility": "Universal",
        "power": "2.4A",
        "warranty": 24,
    }
    
    print(f"Teste Upload für: {test_product['title']}")
    print(f"Barcode: {test_product['barcode']}")
    print(f"Stock Code: {test_product['stock_code']}")
    print()
    
    try:
        uploader = TrendyolUploader()
        result = uploader.upload_product(test_product)
        
        if result.get('success'):
            print(f"  [OK] Upload erfolgreich!")
            print(f"  Batch ID: {result.get('batch_id')}")
            print(f"  Hinweis: Produkt muss in Seller Center manuell gelöscht werden")
            
            # Batch Status prüfen
            batch_id = result.get('batch_id')
            if batch_id:
                print(f"\nBatch Status prüfen...")
                batch_url = f"{config.trendyol_base_url}/integration/product/sellers/{config.trendyol_seller_id}/products/batch-requests/{batch_id}"
                
                auth = (config.trendyol_api_key, config.trendyol_api_secret)
                headers = {'User-Agent': 'ProductUploader/1.0'}
                
                batch_response = requests.get(batch_url, headers=headers, auth=auth, timeout=30)
                if batch_response.status_code == 200:
                    batch_data = batch_response.json()
                    print(f"  Batch Status: {batch_data.get('status')}")
                    print(f"  Created Date: {batch_data.get('createdDate')}")
                
        else:
            print(f"  [FAIL] Upload fehlgeschlagen:")
            print(f"  Error: {result.get('error')}")
            
    except Exception as e:
        print(f"  [FAIL] Exception beim Upload: {e}")
    
    print("\n" + "="*60)
    print("WICHTIG:")
    print("="*60)
    print("1. TEST-Produkte müssen manuell im Seller Center gelöscht werden")
    print("2. Stage API: https://stage.seller.trendyol.com")
    print("3. Live API erst nach erfolgreichen Stage-Tests verwenden")
    print("="*60)

def main():
    """Hauptfunktion."""
    print("TRENDYOL API TEST SCRIPT")
    print("Stage Environment (Test)")
    print()
    
    # API Connection testen
    test_api_connection()
    
    # Nach erfolgreichem Connection Test, Upload testen
    response = input("\nMöchten Sie einen Test-Upload durchführen? (j/n): ")
    if response.lower() in ['j', 'y', 'ja', 'yes']:
        test_product_upload()
    else:
        print("\nTest abgebrochen. API-Verbindung wurde getestet.")
    
    print("\nFertig! Prüfen Sie die Ergebnisse im Seller Center:")
    print("Stage: https://stage.seller.trendyol.com")
    print("Live: https://seller.trendyol.com (erst nach Stage-Tests)")

if __name__ == "__main__":
    main()