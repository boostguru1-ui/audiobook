 """
Konfigurationsvorlage für FULLTECH/AUHMA Produkte.
Anpassen für Ihre spezifischen Produkte.
"""

# Trendyol Kategorie IDs für Ihre Produkte
TRENDYOL_CATEGORIES = {
    # Elektronik > Telefon Aksesuarları
    'charger': 411,          # Ladegeräte (FH7, FC24, etc.)
    'cable': 413,            # Kabel
    'adapter': 411,          # Adapter
    'power_bank': 411,       # Powerbank
    'car_charger': 558,      # Auto-Ladegerät
    'usb_hub': 411,          # USB Hub
}

# Trendyol Marken IDs
TRENDYOL_BRANDS = {
    'FULLTECH': 1791,
    'AUHMA': 1792,
    # Weitere falls benötigt
}

# Produktattribute Mapping
PRODUCT_ATTRIBUTES = {
    # FH Serie (Ladegeräte)
    'FH': {
        'category': 'charger',
        'attributes': {
            'color': 'Siyah',  # Schwarz
            'compatibility': 'Universal',
            'power': '2.4A',
            'warranty': 24,  # Monate
            'connection_type': 'USB-A',
        },
        'dimensional_weight': 0.2,  # Desi
        'weight_grams': 100,
        'dimensions': {'length': 10, 'width': 5, 'height': 2},  # cm
    },
    
    # FC Serie (Kabel)
    'FC': {
        'category': 'cable',
        'attributes': {
            'color': 'Siyah',
            'cable_length': '1m',
            'connection_type': 'USB-A to Micro USB',
            'warranty': 12,
        },
        'dimensional_weight': 0.1,
        'weight_grams': 50,
        'dimensions': {'length': 15, 'width': 3, 'height': 1},
    },
    
    # ARP Serie (Auto-Zubehör)
    'ARP': {
        'category': 'car_charger',
        'attributes': {
            'color': 'Siyah',
            'compatibility': '12V/24V',
            'power': '3.0A',
            'warranty': 18,
        },
        'dimensional_weight': 0.3,
        'weight_grams': 150,
        'dimensions': {'length': 12, 'width': 6, 'height': 3},
    },
}

# Preis-Kalkulation
PRICE_CALCULATION = {
    'exchange_rate_usd_try': 32.0,
    'profit_margin': {
        'low': 80,    # 80% für günstige Produkte
        'medium': 100, # 100% für Standard
        'high': 150,   # 150% für Premium
    },
    'additional_costs': {
        'trendyol_commission': 0.15,  # 15%
        'shipping_cost': 50.0,        # TRY
        'risk_buffer': 0.05,          # 5%
    },
    'vat_rate': 18,  # %
}

# Versand-Konfiguration
SHIPPING_CONFIG = {
    'cargo_company_id': 10,  # Trendyol Express
    'delivery_duration': 3,  # Tage
    'fast_delivery': False,
}

# Bild-Anforderungen
IMAGE_REQUIREMENTS = {
    'min_width': 1200,
    'min_height': 1800,
    'max_images': 8,
    'background_color': 'white',
    'formats': ['jpg', 'jpeg', 'png'],
    'max_size_mb': 5,
}

# Barcode Generierung
BARCODE_CONFIG = {
    'prefix': 'FT',  # FULLTECH
    'separator': '_',
    'generate_if_missing': True,
}

# API Limits
API_LIMITS = {
    'max_products_per_request': 1000,
    'request_delay_seconds': 1,
    'max_retries': 3,
}

def get_product_config(model: str) -> dict:
    """Gibt Konfiguration für ein spezifisches Modell zurück."""
    # Modell-Präfix ermitteln (z.B. 'FH' aus 'FH7')
    prefix = ''
    for key in PRODUCT_ATTRIBUTES.keys():
        if model.upper().startswith(key):
            prefix = key
            break
    
    if not prefix:
        # Default für unbekannte Modelle
        prefix = 'FH'
    
    config = PRODUCT_ATTRIBUTES.get(prefix, PRODUCT_ATTRIBUTES['FH']).copy()
    
    # Kategorie ID hinzufügen
    category_name = config['category']
    config['category_id'] = TRENDYOL_CATEGORIES.get(category_name, 411)
    
    # Marke ermitteln
    if prefix in ['FH', 'FC']:
        config['brand'] = 'FULLTECH'
        config['brand_id'] = TRENDYOL_BRANDS['FULLTECH']
    elif prefix == 'ARP':
        config['brand'] = 'AUHMA'
        config['brand_id'] = TRENDYOL_BRANDS['AUHMA']
    else:
        config['brand'] = 'FULLTECH'
        config['brand_id'] = TRENDYOL_BRANDS['FULLTECH']
    
    return config

def calculate_sale_price(purchase_price_usd: float, product_type: str = 'medium') -> dict:
    """Berechnet Verkaufspreis."""
    exchange_rate = PRICE_CALCULATION['exchange_rate_usd_try']
    margin_percent = PRICE_CALCULATION['profit_margin'].get(product_type, 100)
    vat_rate = PRICE_CALCULATION['vat_rate'] / 100
    commission = PRICE_CALCULATION['additional_costs']['trendyol_commission']
    shipping = PRICE_CALCULATION['additional_costs']['shipping_cost']
    risk = PRICE_CALCULATION['additional_costs']['risk_buffer']
    
    # Basispreis in TRY
    base_price_try = purchase_price_usd * exchange_rate
    
    # Mit Marge
    price_with_margin = base_price_try * (1 + margin_percent / 100)
    
    # Mit zusätzlichen Kosten
    price_with_costs = price_with_margin * (1 + commission + risk) + shipping
    
    # Mit KDV
    price_with_vat = price_with_costs * (1 + vat_rate)
    
    # Listenpreis (20% höher)
    list_price = price_with_vat * 1.2
    
    return {
        'sale_price_try': round(price_with_vat, 2),
        'list_price_try': round(list_price, 2),
        'purchase_price_usd': purchase_price_usd,
        'purchase_price_try': round(base_price_try, 2),
        'margin_percent': margin_percent,
        'vat_rate': PRICE_CALCULATION['vat_rate'],
        'commission_percent': commission * 100,
    }

if __name__ == "__main__":
    # Test der Konfiguration
    test_models = ['FH7', 'FC24', 'ARP-003', 'UNKNOWN']
    
    print("Produkt-Konfiguration Test:")
    print("=" * 50)
    
    for model in test_models:
        config = get_product_config(model)
        print(f"\n{model}:")
        print(f"  Kategorie: {config['category']} (ID: {config.get('category_id', 'N/A')})")
        print(f"  Marke: {config.get('brand', 'N/A')} (ID: {config.get('brand_id', 'N/A')})")
        print(f"  Attribute: {config.get('attributes', {})}")
    
    print("\n" + "=" * 50)
    print("Preis-Kalkulation Test (für $45 Einkauf):")
    
    price_calc = calculate_sale_price(45.0, 'medium')
    for key, value in price_calc.items():
        if 'price' in key:
            print(f"  {key}: {value:,.2f} TRY")
        elif 'percent' in key:
            print(f"  {key}: {value}%")
    
    print("\nEmpfohlener Verkaufspreis:")
    print(f"  Sale Price: {price_calc['sale_price_try']:,.2f} TRY")
    print(f"  List Price: {price_calc['list_price_try']:,.2f} TRY")