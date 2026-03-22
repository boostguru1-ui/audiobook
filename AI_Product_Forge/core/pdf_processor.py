import fitz
import pdfplumber
import re
import os
from typing import List, Dict

class PDFProcessor:
    def __init__(self, output_img_dir="data/extracted_images"):
        self.output_img_dir = output_img_dir
        if not os.path.exists(self.output_img_dir):
            os.makedirs(self.output_img_dir)

    def extract_all(self, pdf_path: str) -> List[Dict]:
        products = []
        doc = fitz.open(pdf_path)
        with pdfplumber.open(pdf_path) as pdf:
            for i, page in enumerate(pdf.pages):
                text = page.extract_text()
                if not text: continue
                
                lines = text.split('\n')
                for line in lines:
                    # Erkennt Modelle (z.B. FH7, ARP-003, FC24)
                    model_match = re.search(r'\b([A-Z]{2,}\d*[-]?\d+)\b', line)
                    if model_match:
                        model = model_match.group(1)
                        # Erkennt Preise mit $
                        price_match = re.search(r'\$(\d+[\.,]?\d*)', line)
                        price = 0.0
                        if price_match:
                            try:
                                price = float(price_match.group(1).replace(',', '.'))
                            except: price = 0.0
                        
                        brand = "FULLTECH"
                        if any(x in model for x in ["ARP", "AUHMA", "AHB"]): brand = "AUHMA"
                        elif "ACL" in model: brand = "ACL"
                        
                        img_path = self._save_page_image(doc, i, model)
                        products.append({
                            "Modell": model, 
                            "Einkaufspreis_USD": price,
                            "Marke": brand, 
                            "Bildpfad": img_path,
                            "Rohdaten": line.strip()
                        })
        doc.close()
        # Dubletten entfernen
        unique_products = {p['Modell']: p for p in products}.values()
        print(f"Abgeschlossen: {len(unique_products)} Produkte in {os.path.basename(pdf_path)} gefunden.")
        return list(unique_products)

    def _save_page_image(self, doc, page_index, model_name):
        try:
            page = doc[page_index]
            image_list = page.get_images(full=True)
            if not image_list: return "data/extracted_images/placeholder.jpg"
            
            xref = image_list[0][0]
            base_image = doc.extract_image(xref)
            ext = base_image["ext"]
            filename = f"{model_name}.{ext}"
            filepath = os.path.join(self.output_img_dir, filename)
            
            with open(filepath, "wb") as f:
                f.write(base_image["image"])
            return filepath
        except:
            return "data/extracted_images/placeholder.jpg"