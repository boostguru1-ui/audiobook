import fitz  # PyMuPDF
import io
from PIL import Image
import os

pdf_file = "FULLTECH&AUHMA_D_LİSTE_03.03.2026.pdf"
output_dir = "produkt_bilder"

if not os.path.exists(output_dir):
    os.makedirs(output_dir)

def extract_images():
    doc = fitz.open(pdf_file)
    image_counter = 0

    for page_index in range(len(doc)):
        page = doc[page_index]
        image_list = page.get_images(full=True)

        print(f"Seite {page_index+1}: {len(image_list)} Bilder gefunden.")

        for img_index, img in enumerate(image_list):
            xref = img[0]
            base_image = doc.extract_image(xref)
            image_bytes = base_image["image"]
            image_ext = base_image["ext"]
            
            # Bild speichern
            image_name = f"bild_seite_{page_index+1}_{img_index}.{image_ext}"
            with open(os.path.join(output_dir, image_name), "wb") as f:
                f.write(image_bytes)
            image_counter += 1

    print(f"Fertig! {image_counter} Bilder wurden im Ordner '{output_dir}' gespeichert.")

if __name__ == "__main__":
    extract_images()