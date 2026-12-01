from pathlib import Path
import pandas as pd

base_dir = Path(__file__).resolve().parent.parent
raw_dir = base_dir / "data" / "raw"
processed_dir = base_dir / "data" / "processed"
raw_dir.mkdir(parents=True, exist_ok=True)
processed_dir.mkdir(parents=True, exist_ok=True)

catalog = pd.DataFrame([
    {"sku_id": "RUN-NEG-42", "product_name": "Zapatilla Runner X Negra 42", "brand": "AeroStep", "category": "Calzado", "target_price": 120.00, "min_price_policy": 108.00},
    {"sku_id": "RUN-BLA-42", "product_name": "Zapatilla Runner X Blanca 42", "brand": "AeroStep", "category": "Calzado", "target_price": 120.00, "min_price_policy": 108.00},
    {"sku_id": "CAF-EXP-01", "product_name": "Cafetera Expreso Pro Inox", "brand": "BaristaHome", "category": "Electro", "target_price": 250.00, "min_price_policy": 230.00},
    {"sku_id": "AUR-BT-500", "product_name": "Auriculares NoiseCancel 500", "brand": "SoundPeak", "category": "Audio", "target_price": 85.00, "min_price_policy": 75.00},
])
catalog.to_csv(raw_dir / "master_sku_catalog.csv", index=False)

mapping = pd.DataFrame([
    {"sku_id": "RUN-NEG-42", "channel": "VTEX_D2C", "external_id": "RUN-NEG-42", "ean": "7791000000011"},
    {"sku_id": "RUN-NEG-42", "channel": "MercadoLibre", "external_id": "MLA14892031", "ean": "7791000000011"},
    {"sku_id": "RUN-NEG-42", "channel": "Amazon", "external_id": "B09XYZ123", "ean": "7791000000011"},
    {"sku_id": "RUN-BLA-42", "channel": "VTEX_D2C", "external_id": "RUN-BLA-42", "ean": "7791000000028"},
    {"sku_id": "RUN-BLA-42", "channel": "MercadoLibre", "external_id": "MLA14892088", "ean": "7791000000028"},
    {"sku_id": "CAF-EXP-01", "channel": "VTEX_D2C", "external_id": "CAF-EXP-01", "ean": "7791000000035"},
    {"sku_id": "CAF-EXP-01", "channel": "MercadoLibre", "external_id": "MLA22004510", "ean": "7791000000035"},
    {"sku_id": "CAF-EXP-01", "channel": "Amazon", "external_id": "B08CAF999", "ean": "7791000000035"},
    {"sku_id": "AUR-BT-500", "channel": "Amazon", "external_id": "B07SND500", "ean": "7791000000042"},
])
mapping.to_csv(raw_dir / "dim_sku_mapping.csv", index=False)

vtex_raw = pd.DataFrame([
    {"snapshot_date": "2026-12-01", "item_code": " run-neg-42 ", "price": 120.00, "stock": 35, "buy_box_won": True, "organic_pos": 1, "sessions": 420, "orders": 22},
    {"snapshot_date": "2026-12-01", "item_code": "RUN-BLA-42", "price": 120.00, "stock": 0, "buy_box_won": True, "organic_pos": 2, "sessions": 310, "orders": 0},
    {"snapshot_date": "2026-12-01", "item_code": "CAF-EXP-01", "price": 250.00, "stock": 14, "buy_box_won": True, "organic_pos": 1, "sessions": 290, "orders": 11},
])
vtex_raw.to_csv(raw_dir / "vtex_d2c_daily.csv", index=False)

meli_raw = pd.DataFrame([
    {"fecha": "2026-12-01", "mla_id": "MLA14892031", "precio_publicado": 118.00, "unidades_disponibles": 50, "gana_catalogo": 1, "posicion_busqueda": 2, "visitas": 1250, "ventas": 48},
    {"fecha": "2026-12-01", "mla_id": "MLA14892031", "precio_publicado": 118.00, "unidades_disponibles": 50, "gana_catalogo": 1, "posicion_busqueda": 2, "visitas": 1250, "ventas": 48},
    {"fecha": "2026-12-01", "mla_id": "MLA14892088", "precio_publicado": 0.00, "unidades_disponibles": 0, "gana_catalogo": 0, "posicion_busqueda": 18, "visitas": 400, "ventas": 0},
    {"fecha": "2026-12-01", "mla_id": "MLA22004510", "precio_publicado": 219.00, "unidades_disponibles": 8, "gana_catalogo": 0, "posicion_busqueda": 5, "visitas": 890, "ventas": 15},
    {"fecha": "2026-12-01", "mla_id": "MLA99999999", "precio_publicado": 99.00, "unidades_disponibles": 12, "gana_catalogo": 1, "posicion_busqueda": 4, "visitas": 300, "ventas": 6},
])
meli_raw.to_csv(raw_dir / "meli_shelf_daily.csv", index=False)

amazon_raw = pd.DataFrame([
    {"date": "2026-12-01", "asin": "B09XYZ123", "listed_price": 125.00, "qty": 20, "has_buy_box": "No", "rank": 4, "sessions": 600, "units_sold": 12},
    {"date": "2026-12-01", "asin": "B08CAF999", "listed_price": 249.00, "qty": 19, "has_buy_box": "Yes", "rank": 1, "sessions": 740, "units_sold": 24},
    {"date": "2026-12-01", "asin": "B07SND500", "listed_price": 85.00, "qty": 3, "has_buy_box": "Yes", "rank": 3, "sessions": 510, "units_sold": 19},
])
amazon_raw.to_csv(raw_dir / "amazon_shelf_daily.csv", index=False)

print(f"Archivos generados en: {raw_dir}")