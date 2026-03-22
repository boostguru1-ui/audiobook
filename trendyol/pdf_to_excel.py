import pdfplumber
import pandas as pd
import re

# Name deiner PDF-Datei
pdf_file = "FULLTECH&AUHMA_D_LİSTE_03.03.2026.pdf"
excel_output = "Marktplatz_Produkte.xlsx"

def extract_data_from_pdf(pdf_path):
    all_data = []
    
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            # Wir extrahieren den Text der Seite
            text = page.extract_text()
            if not text:
                continue
                
            lines = text.split('\n')
            
            # Logik: Wir suchen nach Modell-Codes (z.B. FH2, FH7, FH8)
            # und den dazugehörigen Preisen (z.B. $4, $11)
            for i, line in enumerate(lines):
                # Suche nach Preis (Dollar-Zeichen + Zahl)
                price_match = re.search(r'\$(\d+)', line)
                
                # Suche nach Modellnummer (Großbuchstaben + Zahlen, z.B. FH2)
                model_match = re.search(r'([A-Z]{2,}\d+)', line)
                
                if model_match and price_match:
                    model = model_match.group(1)
                    price_usd = price_match.group(1)
                    
                    # Die Beschreibung steht oft in der Zeile davor oder danach
                    description = lines[i+1] if (i+1) < len(lines) else ""
                    
                    all_data.append({
                        "Partner_Sku": model, # Wichtig für API (StockCode)
                        "Modell": model,
                        "Einkaufspreis_USD": float(price_usd),
                        "Beschreibung": description.strip(),
                        "Marke": "FULLTECH" if "FH" in model else "AUHMA"
                    })

    return all_data

# Hauptprogramm
print("Starte Extraktion...")
extracted_items = extract_data_from_pdf(pdf_file)

if extracted_items:
    df = pd.DataFrame(extracted_items)
    
    # Automatische Preiskalkulation für den türkischen Markt (Beispiel)
    # Wechselkurs USD zu TRY (bitte aktuell anpassen)
    kurs = 32.0 
    # Marge und Steuern (z.B. Einkauf x 2 für Trendyol Gebühren + Gewinn)
    df['Verkaufspreis_TRY'] = df['Einkaufspreis_USD'] * kurs * 2.0
    
    # Als Excel speichern
    df.to_excel(excel_output, index=False)
    print(f"Erfolg! {len(df)} Produkte wurden in '{excel_output}' gespeichert.")
else:
    print("Keine Daten gefunden. Prüfe den Dateinamen.")