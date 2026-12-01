USE DIGITAL_SHELF_BI;
GO

BULK INSERT dbo.unified_shelf_fact
FROM 'C:\Users\gusta\Z_ProyectoPortfolio\digital-shelf-bi-monitor\data\processed\unified_shelf_fact.csv'
WITH (
    FIRSTROW = 2,
    FIELDTERMINATOR = ',',
    ROWTERMINATOR = '0x0a',
    CODEPAGE = '65001',
    TABLOCK
);
GO

----KPIs por canal:----

SELECT * FROM dbo.unified_shelf_fact;

SELECT *
FROM dbo.vw_channel_kpis
ORDER BY total_revenue DESC;


---- Ventas y stock consolidados por SKU maestro: ----

SELECT
    sku_id,
    product_name,
    SUM(orders) AS total_unidades,
    SUM(estimated_revenue) AS facturacion_total,
    SUM(stock_units) AS stock_total
FROM dbo.unified_shelf_fact
GROUP BY sku_id, product_name
ORDER BY facturacion_total DESC;

----Alertas comerciales activas:----

SELECT
    channel,
    sku_id,
    product_name,
    observed_price,
    min_price_policy,
    stock_units,
    commercial_alert
FROM dbo.unified_shelf_fact
WHERE commercial_alert <> 'OK';


USE DIGITAL_SHELF_BI;
GO

UPDATE dbo.unified_shelf_fact
SET commercial_alert = REPLACE(REPLACE(commercial_alert, CHAR(13), ''), CHAR(10), '');
GO

SELECT
    channel,
    sku_id,
    product_name,
    observed_price,
    min_price_policy,
    stock_units,
    commercial_alert
FROM dbo.unified_shelf_fact
WHERE LTRIM(RTRIM(commercial_alert)) <> 'OK';