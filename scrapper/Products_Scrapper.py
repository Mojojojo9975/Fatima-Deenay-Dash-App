import requests
import pandas as pd
import os
import re
import sys

# === Resolve base directory for cross-platform compatibility ===
def get_csv_path():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(sys.executable if getattr(sys, 'frozen', False) else __file__)))
    shared_data_dir = os.path.join(base_dir, "shared_data")
    os.makedirs(shared_data_dir, exist_ok=True)
    return os.path.join(shared_data_dir, "products.csv")

CSV_PATH = get_csv_path()

# API endpoint
url = "https://www.asos.com/api/product/search/v2/categories/27108?offset=0&includeNonPurchasableTypes=restocking&store=ROW&lang=en-GB&currency=USD&rowlength=3&channel=desktop-web&country=PK&customerLoyaltyTier=null&keyStoreDataversion=4i7nlxk-44&limit=72&brand=12117%2C16305"

# Load existing data if available
if os.path.exists(CSV_PATH):
    existing_df = pd.read_csv(CSV_PATH)
    existing_keys = set(existing_df["product_name"] + " - " + existing_df["brand_name"])
else:
    existing_df = pd.DataFrame()
    existing_keys = set()

# Fetch data from ASOS API
response = requests.get(url)
data = response.json()

# === Helper functions ===
def normalize_text(text):
    return re.sub(r"[-_/]", " ", text.lower())

def extract_color(text):
    colors = [
        "black", "white", "blue", "green", "pink", "red", "yellow", "orange", "beige", "grey", "brown", "purple",
        "ivory", "peach", "mint", "lime", "gold", "silver", "baby blue", "coral", "cream"
    ]
    text_norm = normalize_text(text)
    for color in colors:
        if re.search(rf"\b{re.escape(color)}\b", text_norm):
            return color.title()
    return "N/A"

def extract_item_type(text):
    clothing_types = [
        "dress", "top", "t-shirt", "trousers", "shorts", "skirt", "bikini", "bra", "bag", "jacket", "coat", "jeans",
        "shirt", "sweater", "hoodie", "jumper", "swimwear", "suit", "bodysuit", "lingerie", "accessory"
    ]
    shoe_keywords = [
        "shoes", "shoe", "slingback", "sandals", "kitten heel", "heels", "heeled", "pumps", "ballet", "ballet flats",
        "ballerian pumps", "flats", "loafers", "mules", "flat mules", "crocs", "clogs", "trainers", "sneakers",
        "boots", "sliders", "platforms", "heeled sandals", "ankle boots", "knee high boots", "combat boots", "chelsea boots"
    ]

    text_norm = normalize_text(text)

    for keyword in shoe_keywords:
        if re.search(rf"\b{re.escape(keyword)}\b", text_norm):
            return "Shoes"
    for keyword in clothing_types:
        if re.search(rf"\b{re.escape(keyword)}\b", text_norm):
            return keyword.title()
    return "N/A"

# Target brands
target_brands = ["Topshop", "Mango"]
new_products = []

# Process API response
for item in data.get("products", []):
    name = item.get("name", "")
    brand = item.get("brandName") or ""

    # Match brand
    if any(tb.lower() in (brand + " " + name).lower() for tb in target_brands):
        if not brand:
            for tb in target_brands:
                if tb.lower() in name.lower():
                    brand = tb
                    break

        key = f"{name} - {brand}"
        if key not in existing_keys:
            main_image = "https://" + item.get("imageUrl", "").lstrip("/")
            additional_images = item.get("additionalImageUrls", [])
            image_2 = "https://" + additional_images[0].lstrip("/") if additional_images else main_image

            product = {
                "product_name": name,
                "brand_name": brand,
                "price_current": item.get("price", {}).get("current", {}).get("value", ""),
                "image_url_1": main_image,
                "image_url_2": image_2,
                "product_url": "https://www.asos.com/" + item.get("url", "").lstrip("/"),
                "item_type": extract_item_type(name),
                "season": "N/A",
                "color": extract_color(name),
                "date_added": "N/A",
                "social_media_mentions": "N/A",
                "gender_category": "N/A"
            }

            new_products.append(product)

# Save to CSV
if new_products:
    new_df = pd.DataFrame(new_products)
    final_df = pd.concat([existing_df, new_df], ignore_index=True)
    final_df.to_csv(CSV_PATH, index=False)
    print(f"✅ Added {len(new_df)} new products. Total now: {len(final_df)}")
else:
    print("ℹ️ No new products to add.")
