import math
import time
from PIL import Image, ImageDraw, ImageFont
from geopy.geocoders import Nominatim

# --- 1. SETTINGS & CALIBRATION ---
BASE_IMAGE_PATH = "mapa_bacalar_base.png"
FONT_FILE = "Montserrat-Medium.ttf" 
FONT_SIZE = 30
OUTPUT_NAME = "mapa_bacalar_final_color_legend.png"

# EXACT MAP BOUNDARIES (YOUR COORDINATES)
LAT_NORTH = 19.192236
LON_WEST  = -88.886512
LAT_SOUTH = 18.645361
LON_EAST  = -88.009057

# --- 2. DATASET & COLOR CATEGORIES ---
# Defining the legend items and their associated RGB colors
categories = {
    "Milpa / Agricultura": (34, 139, 34),     # Forest Green
    "Meliponicultura": (255, 215, 0),         # Gold/Yellow
    "Lengua maya": (65, 105, 225),             # Royal Blue
    "Gastronomía ancestral": (220, 20, 60),    # Crimson Red
    "Medicina tradicional": (138, 43, 226)     # Blue Violet
}

# Mapping communities to their category for color-coding
community_categories = {
    "Los Divorciados": "Milpa / Agricultura",
    "Buenavista": "Meliponicultura",
    "Maya Balam": "Lengua maya",
    "Kuchumatán": "Gastronomía ancestral",
    "Pedro Antonio Santos": "Medicina tradicional",
    "La Pantera": "Milpa / Agricultura",
    "Reforma Agraria": "Meliponicultura",
    "San Isidro La Laguna": "Lengua maya",
    "Otilio Montaño": "Gastronomía ancestral",
    "Valle Hermoso": "Medicina tradicional",
    "Francisco Villa": "Milpa / Agricultura",
    "San Román": "Meliponicultura",
    "El Cedral": "Lengua maya",
    "5 de Mayo": "Gastronomía ancestral",
    "El Progreso": "Medicina tradicional",
    "Lázaro Cárdenas": "Milpa / Agricultura",
    "Miguel Hidalgo": "Lengua maya",
    "El Limón": "Gastronomía ancestral",
    "Buena Esperanza": "Medicina tradicional",
    "Guadalupe Victoria": "Milpa / Agricultura",
    "Ávila Camacho": "Meliponicultura",
    "Noh-Bec": "Lengua maya",
    "San Fernando": "Gastronomía ancestral",
    "Nuevo Tabasco": "Medicina tradicional",
    "Guadalupe": "Milpa / Agricultura",
    "Chacchoben": "Meliponicultura",
    "Xtomoc": "Lengua maya"
}

# --- 3. GEOPY LOOKUP ---
geolocator = Nominatim(user_agent="bacalar_pharma_mapping_vfinal")

def fetch_coordinates(names_list):
    results = {}
    for name in names_list:
        print(f"Geocoding {name}...")
        query = f"{name}, Bacalar, Quintana Roo, Mexico"
        try:
            location = geolocator.geocode(query)
            if location:
                results[name] = (location.latitude, location.longitude)
            time.sleep(1.1) 
        except:
            print(f"  Error on {name}")
    return results

# --- 4. PREPARE CANVAS ---
try:
    base_map = Image.open(BASE_IMAGE_PATH).convert("RGBA")
except:
    base_map = Image.new("RGBA", (2000, 1500), (210, 240, 210, 255))

W, H = base_map.size
overlay = Image.new("RGBA", (W, H), (255, 255, 255, 0))
draw = ImageDraw.Draw(overlay)

try: font = ImageFont.truetype(FONT_FILE, FONT_SIZE)
except: font = ImageFont.load_default()

def geo_to_pixel(lat, lon):
    x = (lon - LON_WEST) / (LON_EAST - LON_WEST) * W
    y = (1 - (lat - LAT_SOUTH) / (LAT_NORTH - LAT_SOUTH)) * H
    return int(x), int(y)

# --- 5. DRAWING ---
# Fetch coordinates
coords = fetch_coordinates(list(community_categories.keys()) + ["Bacalar"])

for name, (lat, lon) in coords.items():
    if LAT_SOUTH <= lat <= LAT_NORTH and LON_WEST <= lon <= LON_EAST:
        px, py = geo_to_pixel(lat, lon)
        
        if name == "Bacalar":
            # Gold Star for Main Hub
            draw.polygon([(px, py-20), (px+6, py-6), (px+20, py-6), (px+9, py+4), 
                          (px+14, py+18), (px, py+10), (px-14, py+18), (px-9, py+4), 
                          (px-20, py-6), (px-6, py-6)], fill=(255, 223, 0), outline="black")
            draw.text((px + 25, py - 35), name, fill="black", font=font, stroke_width=2, stroke_fill="white")
        else:
            # Color-coded rectangles for communities
            cat = community_categories.get(name)
            color = categories.get(cat, (128, 128, 128)) # Fallback gray
            draw.rectangle([px-18, py-18, px+18, py+18], fill=color+(200,), outline="white")
            draw.text((px + 25, py - 15), name, fill="black", font=font, stroke_width=2, stroke_fill="white")

# --- 6. DRAW TIGHT SOUTHERN LEGEND ---
lx, line_h, title_s, b_offset = 60, 60, 75, 30
total_h = title_s + (len(categories) * line_h)
box_top, box_bottom, box_right = H - total_h - b_offset, H - b_offset, lx + 430

# Background Box
draw.rectangle([lx-20, box_top-20, box_right, box_bottom], fill=(255, 255, 255, 230), outline="black", width=2)
draw.text((lx, box_top), "SIMBOLOGÍA", fill="black", font=font, stroke_width=1, stroke_fill="white")

curr_y = box_top + title_s
for label, color in categories.items():
    draw.rectangle([lx, curr_y, lx+35, curr_y+35], fill=color+(255,), outline="black")
    draw.text((lx + 55, curr_y - 8), label, fill="black", font=font)
    curr_y += line_h

# --- 7. SAVE ---
final = Image.alpha_composite(base_map, overlay)
final.save(OUTPUT_NAME)
print(f"\nFinal Pharmaceutical Map Saved: {OUTPUT_NAME}")
final.show()