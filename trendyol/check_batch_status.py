"""
Prüft den Status des letzten Batch-Uploads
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

print("CHECKING BATCH STATUS")
print("="*60)

# 1. Alle Batches abrufen
print("1. Getting all batches...")
batches_url = f"{BASE_URL}/integration/product/sellers/{SELLER_ID}/products/batch-requests"

response = requests.get(batches_url, headers=headers, timeout=30)

if response.status_code != 200:
    print(f"ERROR: Cannot get batches. Status: {response.status_code}")
    print(f"Response: {response.text[:500]}")
    exit(1)

batches = response.json()
print(f"Found {len(batches)} batches")

if not batches:
    print("No batches found. Product upload may have failed.")
    exit(0)

# Neuesten Batch finden
latest_batch = max(batches, key=lambda x: x.get('createdDate', 0))

batch_id = latest_batch.get('batchRequestId')
status = latest_batch.get('status')
created_date = latest_batch.get('createdDate')
item_count = latest_batch.get('itemCount')

print(f"\n2. Latest Batch:")
print(f"   Batch ID: {batch_id}")
print(f"   Status: {status}")
print(f"   Created: {datetime.fromtimestamp(created_date/1000) if created_date else 'N/A'}")
print(f"   Items: {item_count}")

# 2. Detaillierten Batch Status prüfen
print(f"\n3. Detailed batch status...")
batch_detail_url = f"{BASE_URL}/integration/product/sellers/{SELLER_ID}/products/batch-requests/{batch_id}"

detail_response = requests.get(batch_detail_url, headers=headers, timeout=30)

if detail_response.status_code == 200:
    batch_detail = detail_response.json()
    
    print(f"   Status: {batch_detail.get('status')}")
    print(f"   Source Type: {batch_detail.get('sourceType')}")
    print(f"   Item Count: {batch_detail.get('itemCount')}")
    
    # Items anzeigen
    items = batch_detail.get('items', [])
    if items:
        print(f"\n4. Batch Items ({len(items)}):")
        for i, item in enumerate(items[:5]):  # Erste 5 Items
            print(f"   Item {i+1}:")
            print(f"     Status: {item.get('status')}")
            print(f"     Barcode: {item.get('barcode')}")
            print(f"     Message: {item.get('message', 'N/A')[:100]}")
            
    if len(items) > 5:
        print(f"   ... and {len(items)-5} more items")
        
else:
    print(f"ERROR: Cannot get batch details. Status: {detail_response.status_code}")
    print(f"Response: {detail_response.text[:500]}")

# 3. Produkte im Seller Center suchen
print(f"\n5. Searching for test product in Seller Center...")
print(f"   Test Barcode: TEST1234567890")
print(f"   Test Stock Code: TEST-001")
print()

print("="*60)
print("NEXT STEPS:")
print("="*60)

if status == "SUCCESS":
    print("1. Batch was successful. Product should appear in Seller Center.")
    print("2. Check different sections in Seller Center:")
    print("   - Products > All Products")
    print("   - Products > Pending Approval")
    print("   - Products > Rejected Products")
    print("3. Use search with barcode: TEST1234567890")
    
elif status == "PENDING":
    print("1. Batch is pending approval.")
    print("2. Wait for Trendyol approval (can take hours).")
    print("3. Check 'Pending Approval' section.")
    
elif status == "FAILED":
    print("1. Batch failed. Check error messages above.")
    print("2. Fix issues and try again.")
    
else:
    print(f"1. Batch status: {status}")
    print("2. Check Trendyol documentation for this status.")

print()
print("Seller Center URLs:")
print("Live: https://seller.trendyol.com")
print("Stage: https://stage.seller.trendyol.com")
print("="*60)