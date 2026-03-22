import pandas as pd
import json
import os
from datetime import datetime

class Publisher:
    def __init__(self, config_path="config/settings.json"):
        self.config_path = config_path
        self.settings = self._load_settings()

    def _load_settings(self):
        """Lädt Preiseinstellungen wie Wechselkurs und Marge."""
        if os.path.exists(self.config_path):
            with open(self.config_path, 'r') as f:
                return json.load(f)
        # Standardwerte, falls keine Datei existiert
        return {
            "usd_try_rate": 32.5,
            "profit_margin": 1.8,  # 80% Aufschlag
            "vat_rate": 1.20       # 20% MwSt
        }

    def process_for_platform(self, input_csv: str, platform: str):
        """Berechnet Preise und erstellt das Format für die Zielplattform."""
        df = pd.read_csv(input_csv, sep=";")
        
        # 1. Preiskalkulation
        # Formel: (Einkauf USD * Kurs) * Marge * MwSt
        rate = self.settings["usd_try_rate"]
        margin = self.settings["profit_margin"]
        vat = self.settings["vat_rate"]

        df['Kalkulierter_Preis_TRY'] = df['Einkaufspreis_USD'].apply(
            lambda x: round(x * rate * margin * vat, 2)
        )

        # 2. Plattform-spezifische Anpassung
        if platform.lower() == "trendyol":
            final_df = self._format_trendyol(df)
        elif platform.lower() == "excel_only":
            final_df = df
        else:
            print(f"Plattform {platform} noch nicht implementiert.")
            final_df = df

        # 3. Export
        timestamp = datetime.now().strftime("%Y%m%d_%H%M")
        output_file = f"data/exports/upload_{platform}_{timestamp}.csv"
        final_df.to_csv(output_file, index=False, sep=";")
        
        return output_file

    def _format_trendyol(self, df):
        """Wandelt die Daten in das exakte Trendyol-Format um."""
        # Hier nutzen wir deine Erkenntnisse aus 'direct_api_test.py'
        trendyol_df = pd.DataFrame()
        trendyol_df['barcode'] = df['Modell']  # Oder Marke + Modell
        trendyol_df['title'] = df['Web_Titel']
        trendyol_df['productMainId'] = df['Modell']
        trendyol_df['brandId'] = df['Marke'].apply(lambda x: 1001) # Beispiel ID
        trendyol_df['categoryId'] = 101 # Beispiel ID
        trendyol_df['quantity'] = 100
        trendyol_df['stockCode'] = df['Modell']
        trendyol_df['listPrice'] = df['Kalkulierter_Preis_TRY']
        trendyol_df['salePrice'] = df['Kalkulierter_Preis_TRY'] * 0.9 # 10% Rabatt-Aktion
        trendyol_df['vatRate'] = 20
        # WICHTIG: Hier kommt dein korrekter Bildname rein!
        trendyol_df['images'] = df['Bildpfad'] 
        
        return trendyol_df

# Test
if __name__ == "__main__":
    pub = Publisher()
    # pub.process_for_platform("data/exports/final_data_liste.csv", "trendyol")