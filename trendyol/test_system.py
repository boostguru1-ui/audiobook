"""
Test-Skript für das Produkt-Pipeline-System.
"""

import os
import sys
import logging

# Logging konfigurieren
logging.basicConfig(level=logging.INFO, format='%(message)s')
logger = logging.getLogger(__name__)

def test_imports():
    """Testet ob alle Module importiert werden können."""
    modules = [
        'pdfplumber',
        'fitz',  # PyMuPDF
        'pandas',
        'requests',
        'aiohttp',
        'asyncio',
        'json',
    ]
    
    print("\n" + "="*60)
    print("IMPORT-TEST")
    print("="*60)
    
    for module in modules:
        try:
            __import__(module)
            print(f"[OK] {module}")
        except ImportError as e:
            print(f"[FAIL] {module}: {e}")
    
    print("\n" + "="*60)
    print("EIGENE MODULE TEST")
    print("="*60)
    
    # Eigene Module testen
    own_modules = [
        'config',
        'pdf_extractor',
        'web_data_enricher',
        'marketplace_uploader',
        'run_pipeline',
    ]
    
    for module in own_modules:
        try:
            __import__(module)
            print(f"✓ {module}.py")
        except ImportError as e:
            print(f"✗ {module}.py: {e}")
        except Exception as e:
            print(f"✗ {module}.py: {type(e).__name__}: {e}")

def test_pdf_exists():
    """Testet ob die PDF-Datei existiert."""
    print("\n" + "="*60)
    print("PDF-DATEI TEST")
    print("="*60)
    
    pdf_files = [
        "FULLTECH&AUHMA_D_LİSTE_03.03.2026.pdf",
        "FULLTECH&AUHMA_D_LISTE_03.03.2026.pdf",
    ]
    
    found = False
    for pdf_file in pdf_files:
        if os.path.exists(pdf_file):
            print(f"✓ PDF gefunden: {pdf_file}")
            size_mb = os.path.getsize(pdf_file) / (1024 * 1024)
            print(f"  Größe: {size_mb:.2f} MB")
            found = True
            break
    
    if not found:
        print("✗ Keine PDF-Datei gefunden")
        print("  Erwartete Dateien:")
        for pdf_file in pdf_files:
            print(f"  - {pdf_file}")

def test_directory_structure():
    """Testet die Verzeichnisstruktur."""
    print("\n" + "="*60)
    print("VERZEICHNISSTRUKTUR")
    print("="*60)
    
    directories = [
        "produkt_bilder",
        "output",
        "exports",
        "download",
    ]
    
    for directory in directories:
        if os.path.exists(directory):
            files = os.listdir(directory)
            print(f"✓ {directory}/ ({len(files)} Dateien)")
            if files:
                for file in files[:3]:  # Zeige erste 3 Dateien
                    print(f"    - {file}")
                if len(files) > 3:
                    print(f"    ... und {len(files)-3} weitere")
        else:
            print(f"✗ {directory}/ (nicht vorhanden)")

def test_config():
    """Testet die Konfiguration."""
    print("\n" + "="*60)
    print("KONFIGURATION")
    print("="*60)
    
    try:
        from config import config
        
        print(f"PDF Pfad: {config.pdf_path}")
        print(f"Wechselkurs USD/TRY: {config.exchange_rate_usd_try}")
        print(f"Gewinnmarge: {config.profit_margin_percent}%")
        print(f"KDV Oranı: {config.vat_rate}%")
        print(f"Trendyol aktiviert: {config.trendyol_enabled}")
        print(f"Hepsiburada aktiviert: {config.hepsiburada_enabled}")
        
        # API Keys prüfen
        if config.trendyol_api_key:
            print(f"Trendyol API Key: {'*' * 10}{config.trendyol_api_key[-4:] if len(config.trendyol_api_key) > 4 else ''}")
        else:
            print("Trendyol API Key: Nicht konfiguriert")
            
        if config.hepsiburada_api_key:
            print(f"Hepsiburada API Key: {'*' * 10}{config.hepsiburada_api_key[-4:] if len(config.hepsiburada_api_key) > 4 else ''}")
        else:
            print("Hepsiburada API Key: Nicht konfiguriert")
        
    except Exception as e:
        print(f"✗ Konfigurationsfehler: {e}")

def quick_pdf_test():
    """Führt einen schnellen PDF-Test durch."""
    print("\n" + "="*60)
    print("SCHNELLER PDF-TEST")
    print("="*60)
    
    try:
        from pdf_extractor import extract_products_from_pdf
        
        pdf_file = "FULLTECH&AUHMA_D_LİSTE_03.03.2026.pdf"
        
        if os.path.exists(pdf_file):
            print(f"Teste PDF-Extraktion: {pdf_file}")
            
            # Nur erste 2 Produkte extrahieren (schneller)
            import pdfplumber
            with pdfplumber.open(pdf_file) as pdf:
                first_page_text = pdf.pages[0].extract_text()
                if first_page_text:
                    print(f"✓ Erste Seite hat {len(first_page_text)} Zeichen")
                    
                    # Einfache Modell-Suche
                    import re
                    models = re.findall(r'([A-Z]{2,}\d+)', first_page_text)
                    if models:
                        unique_models = list(set(models))
                        print(f"✓ Gefundene Modelle: {', '.join(unique_models[:5])}")
                        if len(unique_models) > 5:
                            print(f"  ... und {len(unique_models)-5} weitere")
                    else:
                        print("✗ Keine Modelle gefunden")
                else:
                    print("✗ Kein Text auf erster Seite")
            
            # Vollständige Extraktion (optional - kommentiert weil langsamer)
            # print("\nVollständige Extraktion...")
            # products = extract_products_from_pdf(pdf_file)
            # print(f"✓ {len(products)} Produkte extrahiert")
            # for p in products[:3]:
            #     print(f"  - {p.get('model')}: ${p.get('purchase_price_usd', 'N/A')}")
            
        else:
            print(f"✗ PDF nicht gefunden: {pdf_file}")
            
    except Exception as e:
        print(f"✗ PDF-Test fehlgeschlagen: {type(e).__name__}: {e}")

def main():
    """Hauptfunktion für Tests."""
    print("PRODUKT-PIPELINE SYSTEMTEST")
    print("="*60)
    
    # Alle Tests durchführen
    test_imports()
    test_pdf_exists()
    test_directory_structure()
    test_config()
    quick_pdf_test()
    
    print("\n" + "="*60)
    print("NÄCHSTE SCHRITTE:")
    print("="*60)
    print("1. Installiere fehlende Pakete: pip install -r requirements.txt")
    print("2. Playwright Browser: playwright install chromium")
    print("3. API Keys in 'Api Key.txt' eintragen")
    print("4. Pipeline starten: python run_pipeline.py")
    print("5. UI starten: python link_scraper_ui.py")
    print("\nFür erweiterte Tests:")
    print("- Vollständige Pipeline: python run_pipeline.py --no-upload")
    print("- Nur PDF-Extraktion: python -c \"from pdf_extractor import extract_products_from_pdf; print(extract_products_from_pdf('FULLTECH&AUHMA_D_LİSTE_03.03.2026.pdf'))\"")
    print("="*60)

if __name__ == "__main__":
    main()