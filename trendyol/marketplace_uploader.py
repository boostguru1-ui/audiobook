"""
Marketplace Uploader - Lädt Produkte zu Trendyol und Hepsiburada hoch.
"""

import requests
import json
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime
import os
from config import config

logger = logging.getLogger(__name__)

class TrendyolUploader:
    """Uploader für Trendyol Marketplace."""
    
    def __init__(self):
        self.base_url = config.trendyol_base_url
        self.seller_id = config.trendyol_seller_id
        self.api_key = config.trendyol_api_key
        self.api_secret = config.trendyol_api_secret
        
    def upload_product(self, product: Dict[str, Any]) -> Dict[str, Any]:
        """Lädt ein Produkt zu Trendyol hoch."""
        if not all([self.seller_id, self.api_key, self.api_secret]):
            return {
                'success': False,
                'error': 'Trendyol API credentials missing',
                'product': product.get('model', 'Unknown')
            }
        
        try:
            # Produktdaten für Trendyol formatieren
            trendyol_product = self._format_for_trendyol(product)
            
            # API-Endpoint
            url = f"{self.base_url}/integration/product/sellers/{self.seller_id}/products"
            
            # Headers
            headers = {
                'Content-Type': 'application/json',
                'User-Agent': 'ProductUploader/1.0',
            }

            # Basic Auth (requests kümmert sich um Base64-Encoding)
            auth = (self.api_key, self.api_secret)

            # Request senden
            response = requests.post(
                url,
                headers=headers,
                json=trendyol_product,
                auth=auth,
                timeout=30
            )
            
            # Response verarbeiten
            if response.status_code == 200:
                result = response.json()
                batch_id = result.get('batchRequestId', 'Unknown')
                
                logger.info(f"Trendyol upload successful for {product.get('model')}. Batch ID: {batch_id}")
                return {
                    'success': True,
                    'batch_id': batch_id,
                    'product': product.get('model'),
                    'response': result
                }
            else:
                error_msg = f"Status {response.status_code}: {response.text}"
                logger.error(f"Trendyol upload failed: {error_msg}")
                return {
                    'success': False,
                    'error': error_msg,
                    'product': product.get('model', 'Unknown')
                }
                
        except Exception as e:
            logger.error(f"Trendyol upload exception: {e}")
            return {
                'success': False,
                'error': str(e),
                'product': product.get('model', 'Unknown')
            }
    
    def _format_for_trendyol(self, product: Dict[str, Any]) -> Dict[str, Any]:
        """Formatiert Produktdaten für Trendyol API."""
        model = product.get('model', '')
        brand = product.get('brand', 'FULLTECH')
        
        # Kategorie und Marke aus Mapping
        category_id = self._get_trendyol_category(model, product)
        brand_id = self._get_trendyol_brand(brand)
        
        # Preise berechnen
        sale_price = product.get('sale_price_try', 99.99)
        list_price = product.get('list_price_try', sale_price * 1.2)
        
        # Bilder formatieren
        images = []
        for img in product.get('images', [])[:8]:  # Max 8 Bilder
            if isinstance(img, str):
                images.append({'url': img})
            elif isinstance(img, dict) and 'url' in img:
                images.append({'url': img['url']})
        
        # Falls keine Bilder, verwende Platzhalter
        if not images:
            images.append({'url': 'https://via.placeholder.com/1200x1800'})
        
        # Attribute basierend auf Kategorie
        attributes = self._get_trendyol_attributes(product, category_id)
        
        # Versandoptionen
        delivery_option = self._get_delivery_options(product)
        
        trendyol_item = {
            'barcode': product.get('barcode', f'{brand}_{model}'),
            'title': product.get('title', f'{brand} {model}'),
            'productMainId': model,
            'brandId': brand_id,
            'categoryId': category_id,
            'quantity': product.get('quantity', 10),
            'stockCode': product.get('stock_code', model),
            'description': product.get('html_description', product.get('description', f'{brand} {model}')),
            'currencyType': 'TRY',
            'listPrice': round(list_price, 2),
            'salePrice': round(sale_price, 2),
            'vatRate': config.vat_rate,
            'cargoCompanyId': self._get_cargo_company_id(product),
            'dimensionalWeight': product.get('dimensional_weight', self._calculate_dimensional_weight(product)),
            'images': images,
            'attributes': attributes,
            'deliveryOption': delivery_option,
            'shipmentAddressId': config.trendyol_shipment_address_id,
            'returningAddressId': config.trendyol_return_address_id,
        }
        
        # Optionale Felder
        if product.get('lot_number'):
            trendyol_item['lotNumber'] = product['lot_number']
        
        return {'items': [trendyol_item]}
        
        return {'items': [trendyol_item]}
    
    def _get_trendyol_category(self, model: str, product: Dict[str, Any]) -> int:
        """Ermittelt die richtige Trendyol Kategorie ID."""
        # Basierend auf Produkttyp
        model_lower = model.lower()
        
        # Elektronik Kategorien
        if any(keyword in model_lower for keyword in ['fh', 'fc', 'usb', 'charger', 'adapter']):
            return 411  # Elektronik > Telefon Aksesuarları
        elif any(keyword in model_lower for keyword in ['cable', 'kablo', 'wire']):
            return 413  # Elektronik > Kablolar
        elif any(keyword in model_lower for keyword in ['car', 'auto', 'araba']):
            return 558  # Araç > Elektronik
        else:
            return 411  # Default: Elektronik
    
    def _get_trendyol_brand(self, brand: str) -> int:
        """Ermittelt Trendyol Brand ID."""
        brand_map = {
            'FULLTECH': 1791,
            'AUHMA': 1792,
            'ANKER': 16,
            'SAMSUNG': 313003,
            'APPLE': 8117,
        }
        return brand_map.get(brand.upper(), 1791)  # Default FULLTECH
    
    def _get_trendyol_attributes(self, product: Dict[str, Any], category_id: int) -> List[Dict[str, Any]]:
        """Gibt Trendyol-Attribute für das Produkt zurück."""
        attributes = [
            {
                'attributeId': 47,  # Color
                'customAttributeValue': product.get('color', 'Siyah')  # Schwarz
            },
            {
                'attributeId': 3,   # Condition
                'attributeValueId': 998  # New
            },
            {
                'attributeId': 338,  # Garanti Süresi
                'attributeValueId': 6980  # 24 Ay
            }
        ]
        
        # Weitere attribute basierend auf Kategorie
        if category_id == 411:  # Elektronik > Telefon Aksesuarları
            attributes.extend([
                {
                    'attributeId': 339,  # Uyumluluk
                    'customAttributeValue': product.get('compatibility', 'Universal')
                },
                {
                    'attributeId': 340,  # Güç (Power)
                    'customAttributeValue': product.get('power', '2.4A')
                }
            ])
        elif category_id == 413:  # Kablolar
            attributes.extend([
                {
                    'attributeId': 341,  # Kablo Uzunluğu
                    'customAttributeValue': product.get('cable_length', '1m')
                },
                {
                    'attributeId': 342,  # Bağlantı Tipi
                    'customAttributeValue': product.get('connection_type', 'USB-A to Micro USB')
                }
            ])
        
        return attributes
    
    def _get_delivery_options(self, product: Dict[str, Any]) -> Dict[str, Any]:
        """Ermittelt Versandoptionen."""
        return {
            'deliveryDuration': product.get('delivery_duration', 3),  # 3 Tage Standard
            'fastDeliveryType': product.get('fast_delivery_type', '')  # SAME_DAY_SHIPPING oder FAST_DELIVERY
        }
    
    def _get_cargo_company_id(self, product: Dict[str, Any]) -> int:
        """Ermittelt Kargo Firma ID."""
        # Trendyol Kargo Firmen IDs:
        # 10: Trendyol Express
        # 11: Yurtiçi Kargo
        # 12: Aras Kargo
        # 13: MNG Kargo
        # 14: PTT Kargo
        return product.get('cargo_company_id', 10)  # Default: Trendyol Express
    
    def _calculate_dimensional_weight(self, product: Dict[str, Any]) -> float:
        """Berechnet Desi (Volumengewicht)."""
        # Formel: (L x B x H in cm) / 3000
        length = product.get('length_cm', 10)
        width = product.get('width_cm', 5)
        height = product.get('height_cm', 2)
        
        dimensional_weight = (length * width * height) / 3000
        return round(max(dimensional_weight, 0.1), 2)  # Mindestens 0.1 Desi

class HepsiburadaUploader:
    """Uploader für Hepsiburada Marketplace."""
    
    def __init__(self):
        self.base_url = config.hepsiburada_base_url
        self.merchant_id = config.hepsiburada_merchant_id
        self.api_key = config.hepsiburada_api_key
        
    def upload_product(self, product: Dict[str, Any]) -> Dict[str, Any]:
        """Lädt ein Produkt zu Hepsiburada hoch."""
        if not all([self.merchant_id, self.api_key]):
            return {
                'success': False,
                'error': 'Hepsiburada API credentials missing',
                'product': product.get('model', 'Unknown')
            }
        
        try:
            # Hepsiburada unterstützt JSON-Datei-Upload
            # Wir erstellen eine JSON-Datei und senden sie
            hepsiburada_data = self._format_for_hepsiburada(product)
            
            # Datei erstellen
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"hepsiburada_upload_{timestamp}.json"
            filepath = os.path.join(config.output_dir, filename)
            
            os.makedirs(config.output_dir, exist_ok=True)
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump([hepsiburada_data], f, ensure_ascii=False, indent=2)
            
            # API-Endpoint für Datei-Upload
            url = f"{self.base_url}/product/api/products/import"
            
            # Headers
            headers = {
                'User-Agent': 'ProductUploader/1.0',
            }
            
            # Basic Auth vorbereiten
            auth = (self.merchant_id, self.api_key)
            
            # Datei hochladen
            with open(filepath, 'rb') as f:
                files = {'file': (filename, f, 'application/json')}
                response = requests.post(
                    url,
                    headers=headers,
                    auth=auth,
                    files=files,
                    timeout=30
                )
            
            # Response verarbeiten
            if response.status_code == 200:
                result = response.json()
                
                logger.info(f"Hepsiburada upload successful for {product.get('model')}")
                return {
                    'success': True,
                    'product': product.get('model'),
                    'response': result,
                    'file': filename
                }
            else:
                error_msg = f"Status {response.status_code}: {response.text}"
                logger.error(f"Hepsiburada upload failed: {error_msg}")
                return {
                    'success': False,
                    'error': error_msg,
                    'product': product.get('model', 'Unknown'),
                    'file': filename
                }
                
        except Exception as e:
            logger.error(f"Hepsiburada upload exception: {e}")
            return {
                'success': False,
                'error': str(e),
                'product': product.get('model', 'Unknown')
            }
    
    def _format_for_hepsiburada(self, product: Dict[str, Any]) -> Dict[str, Any]:
        """Formatiert Produktdaten für Hepsiburada API."""
        model = product.get('model', '')
        brand = product.get('brand', 'FULLTECH')
        
        # Preise formatieren (Komma als Dezimaltrennzeichen)
        sale_price = product.get('sale_price_try', 99.99)
        price_str = f"{sale_price:.2f}".replace('.', ',')
        
        # Bilder extrahieren
        images = []
        for i, img in enumerate(product.get('images', [])[:5], 1):  # Max 5 Bilder
            if isinstance(img, str):
                images.append((f"Image{i}", img))
            elif isinstance(img, dict) and 'url' in img:
                images.append((f"Image{i}", img['url']))
        
        # Attribute Dictionary erstellen
        attributes = {
            'merchantSku': product.get('stock_code', model),
            'VaryantGroupID': model,
            'Barcode': product.get('barcode', f'{brand}_{model}'),
            'UrunAdi': product.get('title', f'{brand} {model}'),
            'UrunAciklamasi': product.get('description', f'{brand} {model} - Yüksek kaliteli ürün'),
            'Marka': brand,
            'GarantiSuresi': 24,  # 24 ay garanti
            'kg': '1',
            'tax_vat_rate': str(config.vat_rate),
            'price': price_str,
            'stock': str(product.get('quantity', 10)),
        }
        
        # Bilder hinzufügen
        for key, value in images:
            attributes[key] = value
        
        # Variant properties
        attributes['renk_variant_property'] = 'Siyah'
        attributes['ebatlar_variant_property'] = 'Standart'
        
        return {
            'categoryId': 18021982,  # Beispiel Kategorie ID
            'merchant': self.merchant_id,
            'attributes': attributes
        }

def upload_to_trendyol(product: Dict[str, Any], config_obj=None) -> Dict[str, Any]:
    """
    Lädt ein Produkt zu Trendyol hoch.
    """
    if config_obj is None:
        config_obj = config
    
    uploader = TrendyolUploader()
    uploader.base_url = config_obj.trendyol_base_url
    uploader.seller_id = config_obj.trendyol_seller_id
    uploader.api_key = config_obj.trendyol_api_key
    uploader.api_secret = config_obj.trendyol_api_secret
    
    return uploader.upload_product(product)

def upload_to_hepsiburada(product: Dict[str, Any], config_obj=None) -> Dict[str, Any]:
    """
    Lädt ein Produkt zu Hepsiburada hoch.
    """
    if config_obj is None:
        config_obj = config
    
    uploader = HepsiburadaUploader()
    uploader.base_url = config_obj.hepsiburada_base_url
    uploader.merchant_id = config_obj.hepsiburada_merchant_id
    uploader.api_key = config_obj.hepsiburada_api_key
    
    return uploader.upload_product(product)

def batch_upload_products(products: List[Dict[str, Any]], 
                          marketplace: str = "trendyol",
                          config_obj=None) -> Dict[str, Any]:
    """
    Lädt mehrere Produkte zu einem Marketplace hoch.
    """
    if config_obj is None:
        config_obj = config
    
    results = {
        'successful': [],
        'failed': [],
        'total': len(products)
    }
    
    upload_function = upload_to_trendyol if marketplace == "trendyol" else upload_to_hepsiburada
    
    for product in products:
        result = upload_function(product, config_obj)
        
        if result.get('success'):
            results['successful'].append({
                'product': product.get('model', 'Unknown'),
                'batch_id': result.get('batch_id'),
                'file': result.get('file')
            })
        else:
            results['failed'].append({
                'product': product.get('model', 'Unknown'),
                'error': result.get('error', 'Unknown error')
            })
    
    logger.info(f"Batch upload completed: {len(results['successful'])} successful, "
                f"{len(results['failed'])} failed")
    
    return results

if __name__ == "__main__":
    # Test des Uploaders
    import logging
    logging.basicConfig(level=logging.INFO)
    
    # Testprodukt
    test_product = {
        "model": "FH7",
        "brand": "FULLTECH",
        "title": "FULLTECH FH7 Hochleistungs-Ladegerät",
        "description": "Hochwertiges Ladegerät mit schneller Ladefunktion",
        "purchase_price_usd": 45.0,
        "sale_price_try": 2880.0,  # 45 * 32 * 2
        "list_price_try": 3456.0,  # +20%
        "quantity": 10,
        "barcode": "FULLTECH_FH7",
        "stock_code": "FH7",
        "images": [
            "https://via.placeholder.com/1200x1800",
            "https://via.placeholder.com/1200x1800/008000/FFFFFF"
        ],
        "html_description": "<h3>FULLTECH FH7</h3><p>Hochleistungs-Ladegerät</p>",
        "weight": 0.5
    }
    
    print("Testing Trendyol upload (will fail without credentials):")
    trendyol_result = upload_to_trendyol(test_product)
    print(f"Trendyol result: {trendyol_result.get('success', False)}")
    
    print("\nTesting Hepsiburada upload (will fail without credentials):")
    hepsiburada_result = upload_to_hepsiburada(test_product)
    print(f"Hepsiburada result: {hepsiburada_result.get('success', False)}")