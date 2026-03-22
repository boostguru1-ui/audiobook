"""
Web Data Enricher - Ergänzt Produktdaten durch Web-Scraping.
Sucht nach Preisen, Bildern und Beschreibungen auf Cimri, Trendyol, etc.
"""

import asyncio
import aiohttp
from typing import List, Dict, Any, Optional
import logging
from urllib.parse import quote
import json
import os
from config import config

logger = logging.getLogger(__name__)

class WebDataEnricher:
    """Klasse zum Ergänzen von Produktdaten durch Web-Scraping."""
    
    def __init__(self):
        self.session: Optional[aiohttp.ClientSession] = None
        self.semaphore = asyncio.Semaphore(config.max_concurrent_scrapes)
        
    async def __aenter__(self):
        """Async Context Manager Eintritt."""
        self.session = aiohttp.ClientSession(
            headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                'Accept-Language': 'tr-TR,tr;q=0.9,en-US;q=0.8,en;q=0.7',
            }
        )
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async Context Manager Austritt."""
        if self.session:
            await self.session.close()
    
    async def enrich_products(self, products: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Ergänzt eine Liste von Produkten mit Web-Daten.
        """
        logger.info(f"Starte Web-Enrichment für {len(products)} Produkte")
        
        enriched_products = []
        
        # Parallele Verarbeitung
        tasks = []
        for product in products:
            task = self._enrich_single_product(product)
            tasks.append(task)
        
        # Warte auf alle Tasks
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Ergebnisse sammeln
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                logger.error(f"Fehler bei Produkt {products[i].get('model', 'Unknown')}: {result}")
                enriched_products.append(products[i])  # Original behalten
            else:
                enriched_products.append(result)
        
        logger.info(f"Web-Enrichment abgeschlossen")
        return enriched_products
    
    async def _enrich_single_product(self, product: Dict[str, Any]) -> Dict[str, Any]:
        """
        Ergänzt ein einzelnes Produkt mit Web-Daten.
        """
        model = product.get('model', '')
        brand = product.get('brand', 'FULLTECH')
        
        logger.debug(f"Enriching product: {model}")
        
        # Kopie des Produkts erstellen
        enriched = product.copy()
        
        # Suchanfragen für verschiedene Quellen
        search_queries = [
            f"{brand} {model}",
            f"{model}",
            f"{brand} {model} fiyat",  # Türkisch für Preis
        ]
        
        # Parallele Suche auf verschiedenen Plattformen
        tasks = []
        for query in search_queries[:2]:  # Erste 2 Queries
            tasks.append(self._search_cimri(query))
            tasks.append(self._search_trendyol(query))
            tasks.append(self._search_google_shopping(query))
        
        # Warte auf Ergebnisse
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Beste Ergebnisse auswählen
        best_price = None
        best_images = []
        best_description = ""
        best_title = ""
        
        for result in results:
            if isinstance(result, dict):
                # Preis
                if 'price_try' in result and result['price_try']:
                    current_price = self._parse_price(result['price_try'])
                    if current_price and (best_price is None or current_price < best_price):
                        best_price = current_price
                
                # Bilder
                if 'images' in result and result['images']:
                    for img in result['images']:
                        if img not in best_images:
                            best_images.append(img)
                
                # Beschreibung
                if 'description' in result and result['description']:
                    if len(result['description']) > len(best_description):
                        best_description = result['description']
                
                # Titel
                if 'title' in result and result['title']:
                    if not best_title or len(result['title']) > len(best_title):
                        best_title = result['title']
        
        # Enriched Daten aktualisieren
        if best_price:
            enriched['market_price_try'] = best_price
            
        if best_images:
            # Füge neue Bilder hinzu (ohne Duplikate)
            existing_images = set(enriched.get('images', []))
            for img in best_images:
                if img not in existing_images:
                    enriched.setdefault('images', []).append(img)
        
        if best_description:
            enriched['web_description'] = best_description
            
        if best_title:
            enriched['web_title'] = best_title
            if 'title' not in enriched or not enriched['title']:
                enriched['title'] = best_title
        
        # Falls kein Titel vorhanden, generiere einen
        if 'title' not in enriched or not enriched['title']:
            enriched['title'] = f"{brand} {model}"
        
        # Kategorie basierend auf Modell
        enriched['category'] = self._guess_category(model)
        
        return enriched
    
    async def _search_cimri(self, query: str) -> Dict[str, Any]:
        """Sucht Produkte auf Cimri."""
        async with self.semaphore:
            try:
                encoded_query = quote(query)
                url = f"https://www.cimri.com/arama?q={encoded_query}"
                
                async with self.session.get(url, timeout=10) as response:
                    if response.status == 200:
                        html = await response.text()
                        return self._parse_cimri_html(html)
            except Exception as e:
                logger.debug(f"Cimri search failed for '{query}': {e}")
            
            return {}
    
    def _parse_cimri_html(self, html: str) -> Dict[str, Any]:
        """Parst Cimri HTML für Produktdaten."""
        import re
        
        result = {
            'source': 'cimri',
            'price_try': '',
            'images': [],
            'title': '',
            'description': '',
        }
        
        try:
            # Preis extrahieren
            price_patterns = [
                r'"price"\s*:\s*"([\d.,]+)"',
                r'class="[^"]*price[^"]*"[^>]*>([\d.,]+)\s*TL',
                r'data-price="([\d.,]+)"',
            ]
            
            for pattern in price_patterns:
                match = re.search(pattern, html, re.IGNORECASE)
                if match:
                    result['price_try'] = match.group(1)
                    break
            
            # Bild-URL extrahieren
            img_patterns = [
                r'src="(https://[^"]*\.(?:jpg|jpeg|png|webp))"',
                r'data-src="(https://[^"]*\.(?:jpg|jpeg|png|webp))"',
            ]
            
            for pattern in img_patterns:
                matches = re.findall(pattern, html, re.IGNORECASE)
                for img_url in matches[:3]:  # Erste 3 Bilder
                    if img_url not in result['images']:
                        result['images'].append(img_url)
            
            # Titel extrahieren
            title_patterns = [
                r'<h3[^>]*>([^<]+)</h3>',
                r'"title"\s*:\s*"([^"]+)"',
                r'class="[^"]*title[^"]*"[^>]*>([^<]+)</',
            ]
            
            for pattern in title_patterns:
                match = re.search(pattern, html, re.IGNORECASE)
                if match:
                    result['title'] = match.group(1).strip()
                    break
            
        except Exception as e:
            logger.debug(f"Cimri parsing error: {e}")
        
        return result
    
    async def _search_trendyol(self, query: str) -> Dict[str, Any]:
        """Sucht Produkte auf Trendyol."""
        async with self.semaphore:
            try:
                encoded_query = quote(query)
                url = f"https://www.trendyol.com/sr?q={encoded_query}"
                
                async with self.session.get(url, timeout=10) as response:
                    if response.status == 200:
                        html = await response.text()
                        return self._parse_trendyol_html(html)
            except Exception as e:
                logger.debug(f"Trendyol search failed for '{query}': {e}")
            
            return {}
    
    def _parse_trendyol_html(self, html: str) -> Dict[str, Any]:
        """Parst Trendyol HTML für Produktdaten."""
        import re
        import json
        
        result = {
            'source': 'trendyol',
            'price_try': '',
            'images': [],
            'title': '',
            'description': '',
        }
        
        try:
            # JSON-LD Daten extrahieren (strukturierte Daten)
            jsonld_pattern = r'<script type="application/ld\+json">([^<]+)</script>'
            match = re.search(jsonld_pattern, html)
            
            if match:
                try:
                    json_data = json.loads(match.group(1))
                    if isinstance(json_data, dict):
                        if 'offers' in json_data:
                            offers = json_data['offers']
                            if isinstance(offers, dict) and 'price' in offers:
                                result['price_try'] = str(offers['price'])
                            elif isinstance(offers, list) and offers:
                                result['price_try'] = str(offers[0].get('price', ''))
                        
                        if 'image' in json_data:
                            image = json_data['image']
                            if isinstance(image, str):
                                result['images'].append(image)
                            elif isinstance(image, list):
                                result['images'].extend(image[:3])
                        
                        if 'name' in json_data:
                            result['title'] = json_data['name']
                        elif 'description' in json_data:
                            result['description'] = json_data['description']
                except json.JSONDecodeError:
                    pass
            
            # Fallback: Regex für Preis
            if not result['price_try']:
                price_patterns = [
                    r'"salePrice"\s*:\s*"([\d.,]+)"',
                    r'class="[^"]*prc-box-dscntd[^"]*"[^>]*>([\d.,]+)',
                ]
                
                for pattern in price_patterns:
                    match = re.search(pattern, html, re.IGNORECASE)
                    if match:
                        result['price_try'] = match.group(1)
                        break
            
            # Fallback: Regex für Bilder
            if not result['images']:
                img_pattern = r'src="(https://cdn[^"]*\.(?:jpg|jpeg|png|webp))"'
                matches = re.findall(img_pattern, html, re.IGNORECASE)
                result['images'].extend(matches[:3])
            
        except Exception as e:
            logger.debug(f"Trendyol parsing error: {e}")
        
        return result
    
    async def _search_google_shopping(self, query: str) -> Dict[str, Any]:
        """Sucht Produkte über Google Shopping."""
        # Vereinfachte Version - in der Praxis würde man die Google Shopping API verwenden
        return {}
    
    def _parse_price(self, price_str: str) -> Optional[float]:
        """Konvertiert Preis-String zu Float."""
        try:
            # Entferne nicht-numerische Zeichen außer Punkt und Komma
            cleaned = ''.join(c for c in price_str if c.isdigit() or c in ',.')
            
            # Ersetze Komma durch Punkt für Float-Konvertierung
            if ',' in cleaned and '.' in cleaned:
                # Wenn beide vorhanden, Komma ist Tausender-Trennzeichen
                cleaned = cleaned.replace(',', '')
            elif ',' in cleaned:
                # Komma ist Dezimaltrennzeichen
                cleaned = cleaned.replace(',', '.')
            
            return float(cleaned)
        except (ValueError, AttributeError):
            return None
    
    def _guess_category(self, model: str) -> str:
        """Erratet Kategorie basierend auf Modellnummer."""
        model_prefix = model[:2].upper()
        
        category_map = {
            "FH": "Elektronik",
            "FC": "Elektronik",
            "AR": "Auto & Zubehör",
            "AU": "Auto & Zubehör",
        }
        
        return category_map.get(model_prefix, "Elektronik")

async def enrich_products_with_web_data(products: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Hauptfunktion für Web-Enrichment.
    """
    async with WebDataEnricher() as enricher:
        return await enricher.enrich_products(products)

def save_enriched_products(products: List[Dict[str, Any]], filename: str = "enriched_products.json"):
    """Speichert angereicherte Produkte zu JSON."""
    os.makedirs(config.output_dir, exist_ok=True)
    filepath = os.path.join(config.output_dir, filename)
    
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(products, f, ensure_ascii=False, indent=2)
    
    logger.info(f"Enriched products saved: {filepath}")

if __name__ == "__main__":
    # Test des Enrichers
    import logging
    logging.basicConfig(level=logging.INFO)
    
    # Testprodukte
    test_products = [
        {
            "model": "FH7",
            "brand": "FULLTECH",
            "purchase_price_usd": 45.0,
        },
        {
            "model": "FC24",
            "brand": "FULLTECH",
            "purchase_price_usd": 32.0,
        },
    ]
    
    async def test():
        enriched = await enrich_products_with_web_data(test_products)
        print(f"\nEnriched {len(enriched)} products:")
        for p in enriched:
            print(f"- {p.get('model')}: Price: {p.get('market_price_try', 'N/A')} TRY, "
                  f"Images: {len(p.get('images', []))}, Title: {p.get('title', 'N/A')[:50]}...")
        
        save_enriched_products(enriched, "test_enriched.json")
    
    asyncio.run(test())