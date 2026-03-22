"""
Erweiterte PDF-Extraktion für Großhändler-PDFs.
Extrahiert Text, Bilder und strukturierte Produktdaten.
"""

import pdfplumber
import fitz  # PyMuPDF
import re
import os
from typing import List, Dict, Any, Optional
import logging
from dataclasses import dataclass
from config import config

logger = logging.getLogger(__name__)

@dataclass
class ExtractedProduct:
    """Datenklasse für extrahierte Produkte."""
    model: str
    purchase_price_usd: Optional[float] = None
    description: str = ""
    brand: str = ""
    images: List[str] = None
    category: str = ""
    barcode: str = ""
    stock_code: str = ""
    
    def __post_init__(self):
        if self.images is None:
            self.images = []
        
        # Automatische Markenerkennung
        if not self.brand:
            if self.model.startswith("FH") or self.model.startswith("FC"):
                self.brand = "FULLTECH"
            elif self.model.startswith("ARP"):
                self.brand = "AUHMA"
            else:
                self.brand = "FULLTECH"  # Default
        
        # Stock Code setzen
        if not self.stock_code:
            self.stock_code = self.model
        
        # Barcode generieren
        if not self.barcode:
            self.barcode = f"{self.brand}_{self.model}"

class PDFExtractor:
    """Klasse für die Extraktion von Produktdaten aus PDFs."""
    
    def __init__(self, pdf_path: str):
        self.pdf_path = pdf_path
        self.products: List[ExtractedProduct] = []
        
    def extract_all(self) -> List[ExtractedProduct]:
        """Extrahiert alle Produktdaten aus dem PDF."""
        logger.info(f"Extrahiere Daten aus PDF: {self.pdf_path}")
        
        # 1. Textdaten extrahieren
        self._extract_text_data()
        
        # 2. Bilder extrahieren
        self._extract_images()
        
        # 3. Bilder den Produkten zuordnen
        self._match_images_to_products()
        
        logger.info(f"{len(self.products)} Produkte extrahiert")
        return self.products
    
    def _extract_text_data(self):
        """Extrahiert Textdaten aus dem PDF."""
        try:
            with pdfplumber.open(self.pdf_path) as pdf:
                for page_num, page in enumerate(pdf.pages, 1):
                    text = page.extract_text()
                    if not text:
                        continue
                    
                    logger.debug(f"Verarbeite Seite {page_num} mit {len(text)} Zeichen")
                    self._process_page_text(text, page_num)
                    
        except Exception as e:
            logger.error(f"Fehler bei PDF-Text-Extraktion: {e}")
            raise
    
    def _process_page_text(self, text: str, page_num: int):
        """Verarbeitet Text einer einzelnen Seite."""
        lines = text.split('\n')
        
        for i, line in enumerate(lines):
            line_clean = line.strip()
            
            # Modellnummer suchen (verschiedene Formate)
            model_patterns = [
                r'\b([A-Z]{2,}\d+[-]?\d*)\b',  # FH7, FC24, ARP-003
                r'\b(Modell[:\s]+([A-Z0-9-]+))\b',  # Modell: FH7
                r'\b(Artikel[:\s]+([A-Z0-9-]+))\b',  # Artikel: FC24
            ]
            
            model = None
            for pattern in model_patterns:
                match = re.search(pattern, line_clean, re.IGNORECASE)
                if match:
                    # Extrahiere die Modellnummer
                    if len(match.groups()) > 1:
                        model = match.group(2)
                    else:
                        model = match.group(1)
                    break
            
            if not model:
                continue
            
            # Preis suchen
            price = self._extract_price_from_line(line_clean)
            
            # Wenn kein Preis in dieser Zeile, suche in nächsten Zeilen
            if price is None:
                for j in range(1, 4):  # Nächste 3 Zeilen prüfen
                    if i + j < len(lines):
                        next_line = lines[i + j].strip()
                        price = self._extract_price_from_line(next_line)
                        if price is not None:
                            break
            
            # Beschreibung suchen (oft in nächster Zeile)
            description = ""
            if i + 1 < len(lines):
                next_line = lines[i + 1].strip()
                # Prüfe ob nächste Zeile kein Preis oder Modell ist
                if not re.search(r'\$\d+', next_line) and not re.search(r'[A-Z]{2,}\d+', next_line):
                    description = next_line
            
            # Produkt erstellen
            product = ExtractedProduct(
                model=model,
                purchase_price_usd=price,
                description=description,
            )
            
            self.products.append(product)
            logger.debug(f"Produkt gefunden: {model}, Preis: {price}, Beschreibung: {description[:50]}...")
    
    def _extract_price_from_line(self, line: str) -> Optional[float]:
        """Extrahiert Preis aus einer Textzeile."""
        # Verschiedene Preisformate
        price_patterns = [
            r'\$(\d+\.?\d*)',  # $45, $45.99
            r'(\d+\.?\d*)\s*\$',  # 45 $, 45.99 $
            r'Preis[:\s]+\$(\d+\.?\d*)',  # Preis: $45
            r'USD[:\s]+(\d+\.?\d*)',  # USD: 45
        ]
        
        for pattern in price_patterns:
            match = re.search(pattern, line)
            if match:
                try:
                    return float(match.group(1))
                except ValueError:
                    continue
        
        return None
    
    def _extract_images(self):
        """Extrahiert Bilder aus dem PDF."""
        try:
            doc = fitz.open(self.pdf_path)
            image_counter = 0
            
            for page_index in range(len(doc)):
                page = doc[page_index]
                image_list = page.get_images(full=True)
                
                if image_list:
                    logger.debug(f"Seite {page_index + 1}: {len(image_list)} Bilder gefunden")
                    
                    for img_index, img in enumerate(image_list):
                        xref = img[0]
                        base_image = doc.extract_image(xref)
                        image_bytes = base_image["image"]
                        image_ext = base_image["ext"]
                        
                        # Bild speichern
                        image_name = f"pdf_page_{page_index + 1}_img_{img_index}.{image_ext}"
                        image_path = os.path.join(config.images_dir, image_name)
                        
                        with open(image_path, "wb") as f:
                            f.write(image_bytes)
                        
                        # Für spätere Zuordnung speichern
                        self._store_image_metadata(page_index, img_index, image_path)
                        image_counter += 1
            
            doc.close()
            logger.info(f"{image_counter} Bilder extrahiert und gespeichert in {config.images_dir}")
            
        except Exception as e:
            logger.error(f"Fehler bei Bild-Extraktion: {e}")
    
    def _store_image_metadata(self, page_index: int, img_index: int, image_path: str):
        """Speichert Metadaten für extrahierte Bilder."""
        # Einfache Zuordnung: Bilder auf Seite X gehören zu Produkten auf Seite X
        # In einer erweiterten Version könnte man OCR oder Position verwenden
        pass
    
    def _match_images_to_products(self):
        """Ordnet extrahierte Bilder den Produkten zu."""
        # Einfache Heuristik: Bilder auf derselben Seite wie Text
        # In der Praxis würde man hier fortgeschrittene Matching-Algorithmen verwenden
        
        # Liste aller extrahierten Bilder
        image_files = []
        if os.path.exists(config.images_dir):
            for file in os.listdir(config.images_dir):
                if file.lower().endswith(('.png', '.jpg', '.jpeg', '.gif')):
                    image_files.append(os.path.join(config.images_dir, file))
        
        # Einfache Zuordnung: Jedes Produkt bekommt ein Bild (round-robin)
        for i, product in enumerate(self.products):
            if image_files:
                image_index = i % len(image_files)
                product.images.append(image_files[image_index])
    
    def export_to_json(self, filepath: str = "extracted_products.json"):
        """Exportiert extrahierte Produkte zu JSON."""
        output_data = []
        for product in self.products:
            product_dict = {
                "model": product.model,
                "purchase_price_usd": product.purchase_price_usd,
                "description": product.description,
                "brand": product.brand,
                "images": product.images,
                "category": product.category,
                "barcode": product.barcode,
                "stock_code": product.stock_code,
            }
            output_data.append(product_dict)
        
        os.makedirs(os.path.dirname(filepath) if os.path.dirname(filepath) else ".", exist_ok=True)
        
        import json
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(output_data, f, ensure_ascii=False, indent=2)
        
        logger.info(f"Produkte exportiert: {filepath}")

def extract_products_from_pdf(pdf_path: str) -> List[Dict[str, Any]]:
    """
    Hauptfunktion für die PDF-Extraktion.
    Gibt Liste von Produkt-Dictionaries zurück.
    """
    extractor = PDFExtractor(pdf_path)
    products = extractor.extract_all()
    
    # Konvertiere zu Dictionary-Liste
    result = []
    for product in products:
        result.append({
            "model": product.model,
            "purchase_price_usd": product.purchase_price_usd,
            "description": product.description,
            "brand": product.brand,
            "images": product.images,
            "category": product.category,
            "barcode": product.barcode,
            "stock_code": product.stock_code,
        })
    
    return result

if __name__ == "__main__":
    # Test der Extraktion
    import logging
    logging.basicConfig(level=logging.INFO)
    
    pdf_file = "FULLTECH&AUHMA_D_LİSTE_03.03.2026.pdf"
    
    if os.path.exists(pdf_file):
        products = extract_products_from_pdf(pdf_file)
        print(f"\n{len(products)} Produkte extrahiert:")
        for i, p in enumerate(products[:5], 1):  # Zeige erste 5
            print(f"{i}. {p['model']} - ${p.get('purchase_price_usd', 'N/A')} - {p['brand']}")
        
        # Exportieren
        extractor = PDFExtractor(pdf_file)
        extractor.export_to_json("test_extraction.json")
    else:
        print(f"PDF-Datei nicht gefunden: {pdf_file}")