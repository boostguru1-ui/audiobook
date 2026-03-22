"""
Konfiguration für die Produktpipeline.
"""

import json
import os
import re
from dataclasses import dataclass
from typing import Optional

@dataclass
class Config:
    """Hauptkonfigurationsklasse."""
    
    # PDF-Einstellungen
    pdf_path: str = "FULLTECH&AUHMA_D_LİSTE_03.03.2026.pdf"
    
    # API-Einstellungen
    trendyol_enabled: bool = True
    hepsiburada_enabled: bool = True
    
    # Trendyol API
    trendyol_seller_id: Optional[str] = "1151288"
    trendyol_api_key: Optional[str] = "8U4j0T0sApYRzEujrWBe"
    trendyol_api_secret: Optional[str] = "Ewpp9UgsKkKd0MOvcVdy"
    trendyol_base_url: str = "https://stageapigw.trendyol.com"  # Stage für Tests
    trendyol_shipment_address_id: Optional[int] = None  # Sevkiyat Adresi ID
    trendyol_return_address_id: Optional[int] = None    # İade Adresi ID
    
    # Hepsiburada API
    hepsiburada_merchant_id: Optional[str] = None
    hepsiburada_api_key: Optional[str] = None
    hepsiburada_base_url: str = "https://mpop-sit.hepsiburada.com"  # Test-Umgebung
    
    # Preiskalkulation
    exchange_rate_usd_try: float = 32.0  # USD zu TRY
    profit_margin_percent: float = 100.0  # 100% Aufschlag
    vat_rate: int = 18  # KDV Oranı
    
    # Scraping-Einstellungen
    headless_browser: bool = False  # Browser sichtbar für Debugging
    max_concurrent_scrapes: int = 3
    request_delay: float = 2.0  # Sekunden zwischen Requests
    
    # Dateipfade
    output_dir: str = "output"
    images_dir: str = "produkt_bilder"
    exports_dir: str = "exports"
    
    # Kategorie-Mappings (Beispiel - müssen angepasst werden)
    category_mappings = {
        "FH": 411,  # Beispiel: Elektronik Kategorie ID
        "FC": 411,
        "ARP": 411,
    }
    
    # Marken-Mappings
    brand_mappings = {
        "FH": 1791,  # Beispiel: FULLTECH Marken ID
        "FC": 1791,
        "ARP": 1792,  # Beispiel: AUHMA Marken ID
    }
    
    def __post_init__(self):
        """Initialisiert Verzeichnisse."""
        os.makedirs(self.output_dir, exist_ok=True)
        os.makedirs(self.images_dir, exist_ok=True)
        os.makedirs(self.exports_dir, exist_ok=True)
        
        # API Keys aus Datei laden
        self._load_api_keys()
    
    def _load_api_keys(self):
        """Lädt API Keys aus der Textdatei.

        Erwartetes Format (Beispiel):
          Satıcı ID (Cari ID) 1151288
          API Key 8U4j0T0sApYRzEujrWBe
          API Secret Ewpp9UgsKkKd0MOvcVdy

        Das Parsing ist robust gegenüber unterschiedlichen Zeilenformaten.
        """
        try:
            path = "Api Key.txt"
            if os.path.exists(path):
                with open(path, "r", encoding="utf-8") as f:
                    content = f.read()

                # Trendyol
                seller_match = re.search(r"Satıcı\s+ID.*?(\d+)", content)
                if seller_match:
                    self.trendyol_seller_id = seller_match.group(1).strip()

                key_match = re.search(r"API\s*Key\s*[:\s]+([A-Za-z0-9_\-]+)", content)
                if key_match:
                    self.trendyol_api_key = key_match.group(1).strip()

                secret_match = re.search(r"API\s*Secret\s*[:\s]+([A-Za-z0-9_\-]+=*)", content)
                if secret_match:
                    self.trendyol_api_secret = secret_match.group(1).strip()

                # Hepsiburada (falls vorhanden)
                hepsi_key_match = re.search(r"Hepsiburada.*?API\s*Key\s*[:\s]+([A-Za-z0-9_\-]+)", content, re.IGNORECASE)
                if hepsi_key_match:
                    self.hepsiburada_api_key = hepsi_key_match.group(1).strip()

                hepsi_merchant_match = re.search(r"Merchant\s*ID\s*[:\s]+([A-Za-z0-9_\-]+)", content, re.IGNORECASE)
                if hepsi_merchant_match:
                    self.hepsiburada_merchant_id = hepsi_merchant_match.group(1).strip()
        except Exception as e:
            print(f"Warnung: Konnte API Keys nicht laden: {e}")
    
    def save_to_file(self, filepath: str = "config.json"):
        """Speichert Konfiguration in JSON-Datei."""
        config_dict = {
            "trendyol_enabled": self.trendyol_enabled,
            "hepsiburada_enabled": self.hepsiburada_enabled,
            "exchange_rate_usd_try": self.exchange_rate_usd_try,
            "profit_margin_percent": self.profit_margin_percent,
            "vat_rate": self.vat_rate,
            "headless_browser": self.headless_browser,
            "category_mappings": self.category_mappings,
            "brand_mappings": self.brand_mappings,
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(config_dict, f, indent=2, ensure_ascii=False)
    
    @classmethod
    def load_from_file(cls, filepath: str = "config.json"):
        """Lädt Konfiguration aus JSON-Datei."""
        if os.path.exists(filepath):
            with open(filepath, 'r', encoding='utf-8') as f:
                config_dict = json.load(f)
            
            # Erstellt Config-Objekt mit geladenen Werten
            config = cls()
            for key, value in config_dict.items():
                if hasattr(config, key):
                    setattr(config, key, value)
            return config
        return cls()  # Default Konfiguration

# Globale Konfigurationsinstanz
config = Config()