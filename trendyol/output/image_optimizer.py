"""
BILDOPTIMIERUNG FÜR TRENDYOL
Optimiert Bilder für Trendyol Upload-Anforderungen
"""

import os
import sys
from PIL import Image, ImageOps
import glob
from pathlib import Path

print("="*60)
print("TRENDYOL BILDOPTIMIERUNG")
print("="*60)

def optimize_images_for_trendyol(input_dir="produkt_bilder", output_dir="optimized_images"):
    """
    Optimiert alle Bilder für Trendyol Upload
    
    Trendyol Anforderungen:
    - Größe: 1200x1800 Pixel
    - Format: JPEG oder PNG  
    - Hintergrund: Weiß (transparent entfernen)
    - Qualität: Hoch
    """
    
    # Verzeichnisse erstellen
    os.makedirs(output_dir, exist_ok=True)
    
    # Alle Bilddateien finden
    image_extensions = ['*.jpg', '*.jpeg', '*.png', '*.webp', '*.bmp']
    image_files = []
    
    for ext in image_extensions:
        image_files.extend(glob.glob(os.path.join(input_dir, ext)))
        image_files.extend(glob.glob(os.path.join(input_dir, ext.upper())))
    
    print(f"Eingabe: {input_dir} ({len(image_files)} Bilder)")
    print(f"Ausgabe: {output_dir}")
    print(f"Zielgröße: 1200x1800 Pixel")
    print("-"*60)
    
    optimized_count = 0
    error_count = 0
    
    for i, image_path in enumerate(image_files):
        try:
            filename = os.path.basename(image_path)
            output_path = os.path.join(output_dir, filename)
            
            print(f"[{i+1}/{len(image_files)}] {filename}")
            
            # Bild öffnen
            with Image.open(image_path) as img:
                original_size = img.size
                original_mode = img.mode
                
                # 1. Transparenz entfernen (falls vorhanden)
                if img.mode in ('RGBA', 'LA') or (img.mode == 'P' and 'transparency' in img.info):
                    # Weißen Hintergrund erstellen
                    background = Image.new('RGB', img.size, (255, 255, 255))
                    
                    if img.mode == 'RGBA':
                        # RGBA zu RGB konvertieren
                        background.paste(img, mask=img.split()[3])
                    else:
                        background.paste(img)
                    
                    img = background
                
                # 2. Zu RGB konvertieren (falls nicht schon)
                if img.mode != 'RGB':
                    img = img.convert('RGB')
                
                # 3. Größe anpassen (1200x1800)
                target_size = (1200, 1800)
                
                # Seitenverhältnis berechnen
                original_ratio = original_size[0] / original_size[1]
                target_ratio = target_size[0] / target_size[1]
                
                if original_ratio > target_ratio:
                    # Bild ist breiter als Ziel -> nach Höhe skalieren
                    new_height = target_size[1]
                    new_width = int(new_height * original_ratio)
                else:
                    # Bild ist höher als Ziel -> nach Breite skalieren
                    new_width = target_size[0]
                    new_height = int(new_width / original_ratio)
                
                # Hochskalieren (nur wenn kleiner)
                if new_width < target_size[0] or new_height < target_size[1]:
                    img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
                
                # 4. Auf exakte Größe zuschneiden (Center Crop)
                if new_width != target_size[0] or new_height != target_size[1]:
                    left = (new_width - target_size[0]) // 2
                    top = (new_height - target_size[1]) // 2
                    right = left + target_size[0]
                    bottom = top + target_size[1]
                    
                    img = img.crop((left, top, right, bottom))
                
                # 5. Qualität optimieren und speichern
                # Dateiendung beibehalten oder zu .jpg konvertieren
                if filename.lower().endswith(('.png', '.bmp', '.webp')):
                    output_path = output_path.rsplit('.', 1)[0] + '.jpg'
                
                # Mit hoher Qualität speichern
                img.save(output_path, 'JPEG', quality=95, optimize=True)
                
                optimized_count += 1
                
                final_size = img.size
                print(f"  ✓ {original_size} → {final_size}")
                
        except Exception as e:
            error_count += 1
            print(f"  ✗ Fehler: {e}")
    
    print("-"*60)
    print(f"ZUSAMMENFASSUNG:")
    print(f"  Erfolgreich: {optimized_count} Bilder")
    print(f"  Fehler: {error_count} Bilder")
    print(f"  Ausgabe: {output_dir}")
    print("="*60)
    
    return optimized_count, error_count

def create_white_background_images(input_dir="produkt_bilder", output_dir="white_background"):
    """Erstellt Versionen mit weißem Hintergrund"""
    
    os.makedirs(output_dir, exist_ok=True)
    
    image_files = glob.glob(os.path.join(input_dir, "*.jpg"))
    image_files.extend(glob.glob(os.path.join(input_dir, "*.png")))
    
    print(f"\nWEIßER HINTERGRUND")
    print("-"*60)
    
    for image_path in image_files[:10]:  # Nur erste 10
        try:
            filename = os.path.basename(image_path)
            output_path = os.path.join(output_dir, filename)
            
            with Image.open(image_path) as img:
                if img.mode != 'RGB':
                    img = img.convert('RGB')
                
                img.save(output_path, 'JPEG', quality=90)
                
                print(f"  ✓ {filename}")
                
        except Exception as e:
            print(f"  ✗ {filename}: {e}")
    
    print(f"  Fertig! Bilder in: {output_dir}")
    print("="*60)

if __name__ == "__main__":
    # Hauptfunktion
    
    # Prüfen ob produkt_bilder existiert
    if not os.path.exists("produkt_bilder"):
        print("FEHLER: Ordner 'produkt_bilder' nicht gefunden!")
        print("Führen Sie zuerst die PDF-Extraktion aus.")
        sys.exit(1)
    
    # 1. Bilder optimieren
    optimized, errors = optimize_images_for_trendyol()
    
    # 2. Weiße Hintergründe erstellen (optional)
    if optimized > 0:
        create_white_background_images("optimized_images", "white_background_images")
    
    print(f"\nFERTIG! Optimierte Bilder sind bereit für Trendyol Upload.")
    print(f"Verwenden Sie 'optimized_images/' für Ihre Produkte.")