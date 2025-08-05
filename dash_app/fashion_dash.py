import streamlit as st
import pandas as pd
import os
import sys

st.set_page_config(page_title="Fashion MVP", layout="wide")

# Resolve path to shared_data/products.csv
def get_csv_path():
    # Support both script and executable
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(sys.executable if getattr(sys, 'frozen', False) else __file__)))
    shared_data_dir = os.path.join(BASE_DIR, "shared_data")
    os.makedirs(shared_data_dir, exist_ok=True)  # Just in case

    return os.path.join(shared_data_dir, "products.csv")

@st.cache_data
def load_data():
    try:
        CSV_PATH = get_csv_path()
        df = pd.read_csv(CSV_PATH)
        return df
    except FileNotFoundError:
        st.error("No data found. Please run the scraper.")
        return pd.DataFrame()

df = load_data()
df["price_current"] = pd.to_numeric(df["price_current"], errors="coerce")
df.dropna(subset=["price_current"], inplace=True)

if st.button("🔄 Refresh Data"):
    st.cache_data.clear()
    st.rerun()

if not df.empty:
    st.title("🛍️ Fashion Product Gallery")

    # Filters
    with st.container():
        col1, col2, col3 = st.columns(3)
        product_name_filter = col1.text_input("Search Product Name")
        brand = col2.selectbox("Brand", ["All"] + sorted(df["brand_name"].dropna().unique().tolist()))
        item_type = col3.selectbox("Item Type", ["All"] + sorted(df["item_type"].dropna().unique().tolist()))

    filtered = df.copy()
    if product_name_filter:
        filtered = filtered[filtered["product_name"].str.contains(product_name_filter, case=False, na=False)]
    if brand != "All":
        filtered = filtered[filtered["brand_name"] == brand]
    if item_type != "All":
        filtered = filtered[filtered["item_type"] == item_type]

    st.subheader(f"Showing {len(filtered)} products")

    # Display in 3-column grid
    cols_per_row = 3
    rows = [filtered.iloc[i:i + cols_per_row] for i in range(0, len(filtered), cols_per_row)]

    # Add CSS for hover image swap
    st.markdown("""
        <style>
        .product-box {
            position: relative;
            width: 80%;
            margin:20px
        }
        .product-box img {
            width: 100%;
            border-radius: 15px;
            transition: opacity 0.4s ease-in-out;
        }
        .product-box img.back {
            position: absolute;
            top: 0;
            left: 0;
            opacity: 0;
        }
        .product-box:hover img.front {
            opacity: 0;
        }
        .product-box:hover img.back {
            opacity: 1;
        }
        </style>
    """, unsafe_allow_html=True)

    for row_chunk in rows:
        cols = st.columns(cols_per_row)
        for idx, (_, row) in enumerate(row_chunk.iterrows()):
            with cols[idx]:
                img1 = row["image_url_1"]
                img2 = row.get("image_url_2", img1)

                if not img1.startswith("http"):
                    img1 = "https://" + img1.lstrip("/")
                if not img2.startswith("http"):
                    img2 = "https://" + img2.lstrip("/")

                html = f"""
                <a href="{row['product_url']}" target="_blank">
                    <div class="product-box">
                        <img class="front" src="{img1}" alt="Product Image">
                        <img class="back" src="{img2}" alt="Hover Image">
                    </div>
                </a>
                """
                st.markdown(html, unsafe_allow_html=True)
else:
    st.warning("No products to display.")
