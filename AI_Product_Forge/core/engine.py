from core.pdf_processor import PDFProcessor
import pandas as pd
import os

def run_extraction_pipeline(pdf_list):
    processor = PDFProcessor()
    all_data = []
    
    for pdf in pdf_list:
        print(f"Starte Verarbeitung: {pdf}")
        data = processor.extract_all(pdf)
        all_data.extend(data)
    
    if all_data:
        df = pd.DataFrame(all_data)
        output_path = "data/exports/rohdaten_liste.csv"
        df.to_csv(output_path, index=False, sep=";")
        return output_path
    return None