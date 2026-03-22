"""
Haupt-Pipeline für automatische Produktverarbeitung.
Orchestriert alle Agenten: PDF-Extraktion, Web-Scraping, API-Upload.
"""

import asyncio
import json
import os
import sys
import logging
from datetime import datetime
from typing import List, Dict, Any

# Eigene Module importieren
from pdf_extractor import extract_products_from_pdf
from web_data_enricher import enrich_products_with_web_data, save_enriched_products
from marketplace_uploader import upload_to_trendyol, upload_to_hepsiburada, batch_upload_products
from config import config

# Logging konfigurieren
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('pipeline.log', encoding='utf-8'),
        logging.StreamHandler(stream=sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

class ProductPipeline:
    """Haupt-Pipeline für Produktverarbeitung."""
    
    def __init__(self, pdf_path: str = None):
        self.pdf_path = pdf_path or config.pdf_path
        self.products: List[Dict[str, Any]] = []
        self.results = {
            'extraction': {'count': 0, 'success': False},
            'enrichment': {'count': 0, 'success': False},
            'trendyol': {'successful': 0, 'failed': 0},
            'hepsiburada': {'successful': 0, 'failed': 0},
        }
    
    def run(self, upload_to_marketplaces: bool = True):
        """Führt die komplette Pipeline aus."""
        logger.info("=" * 60)
        logger.info("STARTE PRODUKT-PIPELINE")
        logger.info("=" * 60)
        
        try:
            # Phase 1: PDF-Extraktion
            self._extract_from_pdf()
            
            # Phase 2: Web-Enrichment
            self._enrich_from_web()
            
            # Phase 3: Datenbereinigung
            self._clean_and_format()
            
            # Phase 4: Export
            self._export_results()
            
            # Phase 5: Upload zu Marktplätzen
            if upload_to_marketplaces:
                self._upload_to_marketplaces()
            
            logger.info("=" * 60)
            logger.info("PIPELINE ERFOLGREICH ABGESCHLOSSEN")
            logger.info("=" * 60)
            self._print_summary()
            
        except Exception as e:
            logger.error(f"Pipeline fehlgeschlagen: {e}")
            raise
    
    def _extract_from_pdf(self):
        """Extrahiert Produkte aus PDF."""
        logger.info("\n[PHASE 1] PDF-Extraktion")
        logger.info("-" * 40)
        
        if not os.path.exists(self.pdf_path):
            raise FileNotFoundError(f"PDF nicht gefunden: {self.pdf_path}")
        
        self.products = extract_products_from_pdf(self.pdf_path)
        self.results['extraction']['count'] = len(self.products)
        self.results['extraction']['success'] = True
        
        logger.info(f"✓ {len(self.products)} Produkte extrahiert")
        
        # Zwischenspeicherung
        self._save_to_json(self.products, "01_pdf_extracted.json")
    
    async def _enrich_from_web_async(self):
        """Asynchrone Web-Enrichment."""
        logger.info("\n[PHASE 2] Web-Enrichment")
        logger.info("-" * 40)
        
        self.products = await enrich_products_with_web_data(self.products)
        self.results['enrichment']['count'] = len(self.products)
        self.results['enrichment']['success'] = True
        
        logger.info(f"✓ {len(self.products)} Produkte angereichert")
        
        # Speichern
        save_enriched_products(self.products, "02_web_enriched.json")
    
    def _enrich_from_web(self):
        """Synchroner Wrapper für Web-Enrichment."""
        asyncio.run(self._enrich_from_web_async())
    
    def _clean_and_format(self):
        """Bereinigt und formatiert Produktdaten."""
        logger.info("\n[PHASE 3] Datenbereinigung")
        logger.info("-" * 40)
        
        cleaned_count = 0
        for product in self.products:
            # Preise berechnen
            self._calculate_prices(product)
            
            # Pflichtfelder sicherstellen
            self._ensure_required_fields(product)
            
            # Bilder validieren
            self._validate_images(product)
            
            cleaned_count += 1
        
        logger.info(f"✓ {cleaned_count} Produkte bereinigt")
        self._save_to_json(self.products, "03_cleaned.json")
    
    def _calculate_prices(self, product: Dict[str, Any]):
        """Berechnet Verkaufspreise."""
        purchase_usd = product.get('purchase_price_usd', 0)
        
        if purchase_usd:
            # USD zu TRY
            purchase_try = purchase_usd * config.exchange_rate_usd_try
            
            # Marge hinzufügen
            margin = config.profit_margin_percent / 100
            sale_price = purchase_try * (1 + margin)
            
            # Runden
            product['sale_price_try'] = round(sale_price, 2)
            product['list_price_try'] = round(sale_price * 1.2, 2)  # +20%
        else:
            # Fallback
            product['sale_price_try'] = 99.99
            product['list_price_try'] = 119.99
    
    def _ensure_required_fields(self, product: Dict[str, Any]):
        """Stellt sicher, dass alle Pflichtfelder vorhanden sind."""
        # Titel
        if 'title' not in product or not product['title']:
            product['title'] = f"{product.get('brand', '')} {product.get('model', '')}".strip()
        
        # Beschreibung
        if 'description' not in product or not product['description']:
            product['description'] = f"{product['title']} - Hochwertiges Produkt"
        
        # HTML-Beschreibung
        if 'html_description' not in product:
            product['html_description'] = f"""
            <h3>{product['title']}</h3>
            <p>{product['description']}</p>
            <p><strong>Marke:</strong> {product.get('brand', '')}</p>
            <p><strong>Modell:</strong> {product.get('model', '')}</p>
            """
        
        # Stock Code
        if 'stock_code' not in product:
            product['stock_code'] = product.get('model', '')
        
        # Barcode
        if 'barcode' not in product:
            product['barcode'] = f"{product.get('brand', '')}_{product.get('model', '')}"
        
        # Menge
        if 'quantity' not in product:
            product['quantity'] = 10
    
    def _validate_images(self, product: Dict[str, Any]):
        """Validiert und bereinigt Bilder."""
        images = product.get('images', [])
        valid_images = []
        
        for img in images:
            if isinstance(img, str) and img.startswith('http'):
                valid_images.append(img)
            elif isinstance(img, dict) and 'url' in img:
                valid_images.append(img['url'])
        
        # Maximal 8 Bilder (Trendyol Limit)
        product['images'] = valid_images[:8]
        
        # Falls keine Bilder, Platzhalter
        if not product['images']:
            product['images'] = ['https://via.placeholder.com/1200x1800']
    
    def _export_results(self):
        """Exportiert Ergebnisse zu verschiedenen Formaten."""
        logger.info("\n[PHASE 4] Export")
        logger.info("-" * 40)
        
        # 1. JSON Export
        self._save_to_json(self.products, "final_products.json")
        
        # 2. Excel Export
        self._export_to_excel()
        
        # 3. CSV Export
        self._export_to_csv()
        
        logger.info("✓ Ergebnisse exportiert (JSON, Excel, CSV)")
    
    def _save_to_json(self, data: List[Dict[str, Any]], filename: str):
        """Speichert Daten zu JSON."""
        os.makedirs(config.output_dir, exist_ok=True)
        filepath = os.path.join(config.output_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        logger.debug(f"  → {filename}")
    
    def _export_to_excel(self):
        """Exportiert zu Excel."""
        try:
            import pandas as pd
            
            df = pd.DataFrame(self.products)
            
            # Wichtige Spalten auswählen
            columns = ['model', 'title', 'brand', 'purchase_price_usd', 
                      'sale_price_try', 'list_price_try', 'quantity',
                      'barcode', 'stock_code', 'description']
            
            # Nur vorhandene Spalten
            available_cols = [c for c in columns if c in df.columns]
            df_export = df[available_cols]
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"products_export_{timestamp}.xlsx"
            filepath = os.path.join(config.exports_dir, filename)
            
            df_export.to_excel(filepath, index=False)
            logger.debug(f"  → {filename}")
            
        except ImportError:
            logger.warning("Pandas nicht installiert, Excel-Export übersprungen")
        except Exception as e:
            logger.error(f"Excel-Export fehlgeschlagen: {e}")
    
    def _export_to_csv(self):
        """Exportiert zu CSV."""
        try:
            import pandas as pd
            
            df = pd.DataFrame(self.products)
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"products_export_{timestamp}.csv"
            filepath = os.path.join(config.exports_dir, filename)
            
            df.to_csv(filepath, index=False, encoding='utf-8-sig')
            logger.debug(f"  → {filename}")
            
        except ImportError:
            logger.warning("Pandas nicht installiert, CSV-Export übersprungen")
        except Exception as e:
            logger.error(f"CSV-Export fehlgeschlagen: {e}")
    
    def _upload_to_marketplaces(self):
        """Lädt Produkte zu Marktplätzen hoch."""
        logger.info("\n[PHASE 5] Marketplace Upload")
        logger.info("-" * 40)
        
        # Trendyol
        if config.trendyol_enabled and config.trendyol_api_key:
            logger.info("Trendyol Upload...")
            trendyol_results = batch_upload_products(
                self.products, 
                marketplace="trendyol",
                config_obj=config
            )
            self.results['trendyol'] = {
                'successful': len(trendyol_results['successful']),
                'failed': len(trendyol_results['failed'])
            }
            logger.info(f"  → {self.results['trendyol']['successful']} erfolgreich, "
                       f"{self.results['trendyol']['failed']} fehlgeschlagen")
        else:
            logger.info("Trendyol Upload deaktiviert oder keine API Keys")
        
        # Hepsiburada
        if config.hepsiburada_enabled and config.hepsiburada_api_key:
            logger.info("Hepsiburada Upload...")
            hepsiburada_results = batch_upload_products(
                self.products, 
                marketplace="hepsiburada",
                config_obj=config
            )
            self.results['hepsiburada'] = {
                'successful': len(hepsiburada_results['successful']),
                'failed': len(hepsiburada_results['failed'])
            }
            logger.info(f"  → {self.results['hepsiburada']['successful']} erfolgreich, "
                       f"{self.results['hepsiburada']['failed']} fehlgeschlagen")
        else:
            logger.info("Hepsiburada Upload deaktiviert oder keine API Keys")
    
    def _print_summary(self):
        """Gibt Zusammenfassung aus."""
        logger.info("\n" + "=" * 60)
        logger.info("ZUSAMMENFASSUNG")
        logger.info("=" * 60)
        
        logger.info(f"PDF-Extraktion: {self.results['extraction']['count']} Produkte")
        logger.info(f"Web-Enrichment: {self.results['enrichment']['count']} Produkte")
        
        if config.trendyol_enabled:
            logger.info(f"Trendyol Upload: {self.results['trendyol']['successful']} erfolgreich, "
                       f"{self.results['trendyol']['failed']} fehlgeschlagen")
        
        if config.hepsiburada_enabled:
            logger.info(f"Hepsiburada Upload: {self.results['hepsiburada']['successful']} erfolgreich, "
                       f"{self.results['hepsiburada']['failed']} fehlgeschlagen")
        
        logger.info(f"\nExportierte Dateien in: {config.output_dir}/")
        logger.info(f"Exportierte Dateien in: {config.exports_dir}/")
        logger.info(f"Bilder in: {config.images_dir}/")
        logger.info("=" * 60)

def main():
    """Hauptfunktion für Kommandozeilennutzung."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Automatische Produktpipeline für Marktplätze'
    )
    parser.add_argument(
        '--pdf', 
        default=config.pdf_path,
        help='Pfad zur PDF-Datei'
    )
    parser.add_argument(
        '--no-upload', 
        action='store_true',
        help='Kein Upload zu Marktplätzen'
    )
    parser.add_argument(
        '--config', 
        default='config.json',
        help='Pfad zur Konfigurationsdatei'
    )
    
    args = parser.parse_args()
    
    # Konfiguration laden
    from config import Config
    loaded_config = Config.load_from_file(args.config)
    
    # Globale config aktualisieren
    import sys
    current_module = sys.modules[__name__]
    current_module.config = loaded_config
    
    # Pipeline ausführen
    pipeline = ProductPipeline(args.pdf)
    pipeline.run(upload_to_marketplaces=not args.no_upload)

if __name__ == "__main__":
    main()