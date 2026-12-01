from pathlib import Path
import pandas as pd
import numpy as np

base_dir = Path(__file__).resolve().parent.parent
raw_dir = base_dir / "data" / "raw"
processed_dir = base_dir / "data" / "processed"
processed_dir.mkdir(parents=True, exist_ok=True)

# 1. Cargar catálogo maestro y tabla puente
catalog = pd.read_csv(raw_dir / "master_sku_catalog.csv")
mapping = pd.read_csv(raw_dir / "dim_sku_mapping.csv")

mapping["external_id_clean"] = mapping["external_id"].astype(str).str.strip().str.upper()

# 2. Normalizar esquema de cada canal a un formato común
vtex = pd.read_csv(raw_dir / "vtex_d2c_daily.csv").rename(columns={
    "snapshot_date": "date",
    "item_code": "external_id",
    "price": "observed_price",
    "stock": "stock_units",
    "buy_box_won": "buy_box_won",
    "organic_pos": "organic_rank",
    "sessions": "sessions",
    "orders": "orders"
})
vtex["channel"] = "VTEX_D2C"
vtex["buy_box_won"] = vtex["buy_box_won"].astype(int)

meli = pd.read_csv(raw_dir / "meli_shelf_daily.csv").rename(columns={
    "fecha": "date",
    "mla_id": "external_id",
    "precio_publicado": "observed_price",
    "unidades_disponibles": "stock_units",
    "gana_catalogo": "buy_box_won",
    "posicion_busqueda": "organic_rank",
    "visitas": "sessions",
    "ventas": "orders"
})
meli["channel"] = "MercadoLibre"

amazon = pd.read_csv(raw_dir / "amazon_shelf_daily.csv").rename(columns={
    "date": "date",
    "asin": "external_id",
    "listed_price": "observed_price",
    "qty": "stock_units",
    "has_buy_box": "buy_box_won",
    "rank": "organic_rank",
    "sessions": "sessions",
    "units_sold": "orders"
})
amazon["channel"] = "Amazon"
amazon["buy_box_won"] = amazon["buy_box_won"].map({"Yes": 1, "No": 0}).fillna(0).astype(int)

# 3. Consolidar y auditar duplicados
all_channels = pd.concat([vtex, meli, amazon], ignore_index=True)
all_channels["external_id_clean"] = all_channels["external_id"].astype(str).str.strip().str.upper()

duplicates = all_channels[all_channels.duplicated(subset=["date", "channel", "external_id_clean"], keep="first")].copy()
duplicates["audit_issue"] = "DUPLICATE_SNAPSHOT"

clean_channels = all_channels.drop_duplicates(subset=["date", "channel", "external_id_clean"], keep="first").copy()

# 4. Cruce con Tabla Puente (LEFT JOIN para capturar SKUs huérfanos)
merged = clean_channels.merge(
    mapping[["sku_id", "channel", "external_id_clean", "ean"]],
    on=["channel", "external_id_clean"],
    how="left"
)

unmapped = merged[merged["sku_id"].isna()].copy()
unmapped["audit_issue"] = "UNMAPPED_EXTERNAL_ID"

audit_log = pd.concat([duplicates, unmapped], ignore_index=True)
audit_log.to_csv(processed_dir / "data_quality_exceptions.csv", index=False)

# 5. Enriquecer registros válidos con Catálogo Maestro y calcular KPIs
valid_fact = merged[merged["sku_id"].notna()].merge(catalog, on="sku_id", how="left")
valid_fact["valid_price"] = np.where(valid_fact["observed_price"] > 0, valid_fact["observed_price"], np.nan)

valid_fact["is_available"] = (valid_fact["stock_units"] > 0).astype(int)
valid_fact["price_index"] = (valid_fact["valid_price"] / valid_fact["target_price"]).round(3)
valid_fact["conversion_rate"] = np.where(
    valid_fact["sessions"] > 0,
    (valid_fact["orders"] / valid_fact["sessions"]).round(4),
    0.0
)
valid_fact["estimated_revenue"] = (valid_fact["orders"] * valid_fact["valid_price"].fillna(0)).round(2)

def classify_alert(row):
    alerts = []
    if row["stock_units"] == 0:
        alerts.append("OUT_OF_STOCK")
    elif row["stock_units"] <= 5:
        alerts.append("LOW_STOCK_RISK")
    if pd.notna(row["valid_price"]) and row["valid_price"] < row["min_price_policy"]:
        alerts.append("MAP_PRICE_VIOLATION")
    if row["buy_box_won"] == 0 and row["channel"] != "VTEX_D2C":
        alerts.append("BUY_BOX_LOST")
    if row["organic_rank"] > 10:
        alerts.append("LOW_SHELF_VISIBILITY")
    return " | ".join(alerts) if alerts else "OK"

valid_fact["commercial_alert"] = valid_fact.apply(classify_alert, axis=1)

cols_order = [
    "date", "sku_id", "product_name", "brand", "category", "channel", "external_id_clean",
    "observed_price", "target_price", "min_price_policy", "price_index",
    "stock_units", "is_available", "buy_box_won", "organic_rank",
    "sessions", "orders", "conversion_rate", "estimated_revenue", "commercial_alert"
]
valid_fact[cols_order].to_csv(processed_dir / "unified_shelf_fact.csv", index=False)

print(f"Conciliación completada: {len(valid_fact)} registros válidos | {len(audit_log)} excepciones detectadas.")