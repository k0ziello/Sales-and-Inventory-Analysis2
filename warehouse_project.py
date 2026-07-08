import sqlite3
import pandas as pd

data = pd.read_csv("Warehouse_and_Retail_Sales.csv")
columns = data.columns
new_columns = []
for i in columns:
    i = i.lower().replace(' ', '_')
    new_columns.append(i)
data.columns = new_columns

data["item_type"] = data["item_type"].fillna("WINE")
data["supplier"] = data["supplier"].fillna("Corrections")
data["total_sales"] = data["retail_sales"] + data["warehouse_sales"]
def pora_roku(msc):
    if msc in [6, 7, 8]:
        return "Lato"
    elif msc in [9, 10, 11]:
        return "Jesien"
    elif msc in [12, 1, 2]:
        return "Zima"
    else:
        return "Wiosna"

data["pora_roku"] = data["month"].apply(pora_roku)

sprzedaz_sezonowa = data.groupby(['item_code', 'pora_roku'])['total_sales'].sum().reset_index()
calkowita_sprzedaz = data.groupby('item_code')['total_sales'].sum().reset_index()
calkowita_sprzedaz.rename(columns={'total_sales': 'suma_roczna'}, inplace=True)

najlepszy_sezon = sprzedaz_sezonowa.groupby('item_code')['total_sales'].max().reset_index()
najlepszy_sezon.rename(columns={'total_sales': 'max_w_sezonie'}, inplace=True)

statystyki = pd.merge(najlepszy_sezon, calkowita_sprzedaz, on='item_code')
statystyki['czy_sezonowy'] = (statystyki['max_w_sezonie'] / statystyki['suma_roczna']) > 0.70

data = pd.merge(data, statystyki[['item_code', 'czy_sezonowy']], on='item_code', how='left')
def marza_magazynowa(wiersz):
    if wiersz["total_sales"] == 0:
        return 0.0
    return wiersz["warehouse_sales"] / wiersz["total_sales"]

data["warehouse_margin"] = data.apply(marza_magazynowa, axis=1)

connection = sqlite3.connect("w.db")
data.to_sql("warehouse", connection, if_exists='replace', index=False)

best_product_per_supplier = """
WITH najlepsza_sprzedaz AS (
    SELECT supplier, item_code, SUM(retail_sales) AS sprzedaz_detaliczna 
    FROM warehouse 
    GROUP BY supplier, item_code
), 
zwiniete AS (
    SELECT supplier, item_code, RANK() OVER(PARTITION BY supplier ORDER BY sprzedaz_detaliczna DESC) AS ranking, sprzedaz_detaliczna 
    FROM najlepsza_sprzedaz
)
SELECT supplier, item_code, sprzedaz_detaliczna 
FROM zwiniete 
WHERE ranking=1
"""
#print(pd.read_sql(best_product_per_supplier, connection))

how_sales_changes = """
WITH pomocnicza AS (
    SELECT year, month, SUM(total_sales) AS laczna_sprzedaz 
    FROM warehouse 
    GROUP BY year, month
), 
roznica AS (
    SELECT year, month, laczna_sprzedaz, LAG(laczna_sprzedaz) OVER(ORDER BY year, month) AS poprzedni_msc 
    FROM pomocnicza
)
SELECT 
    year, 
    month, 
    laczna_sprzedaz, 
    poprzedni_msc,
    ((laczna_sprzedaz - poprzedni_msc) * 100.0) / poprzedni_msc AS roznica_procentowa 
FROM roznica
"""
#print(pd.read_sql(how_sales_changes, connection))

greatest_avg_warehouse_margin = """
SELECT item_type, AVG(warehouse_margin) AS srednia 
FROM warehouse 
GROUP BY item_type 
ORDER BY srednia DESC 
LIMIT 1
"""
#print(pd.read_sql(greatest_avg_warehouse_margin, connection))

top_3_products_by_item_code = """
WITH sprzedaz_prod AS (
    SELECT item_code, item_type, SUM(warehouse_sales) AS suma_hurtowa 
    FROM warehouse 
    GROUP BY item_type, item_code
), 
ranking_prod AS (
    SELECT item_code, item_type, suma_hurtowa, RANK() OVER(PARTITION BY item_type ORDER BY suma_hurtowa DESC) AS ranking 
    FROM sprzedaz_prod
) 
SELECT item_code, item_type, suma_hurtowa, ranking 
FROM ranking_prod 
WHERE ranking BETWEEN 1 AND 3
"""
#print(pd.read_sql(top_3_products_by_item_code, connection))

suppliers_2018_worse_2017 = """
WITH sprz2017 AS (
    SELECT supplier, year, SUM(total_sales) AS sprz_2017 
    FROM warehouse 
    WHERE year=2017 
    GROUP BY year, supplier
), 
sprz2018 AS (
    SELECT supplier, year, SUM(total_sales) AS sprz_2018 
    FROM warehouse 
    WHERE year=2018 
    GROUP BY year, supplier
)
SELECT 
    sprz2017.supplier, 
    sprz_2017, 
    sprz_2018,
    ((sprz_2017 - sprz_2018) * 100.0) / sprz_2017 AS procent_spadku 
FROM sprz2017 
JOIN sprz2018 ON sprz2017.supplier=sprz2018.supplier 
WHERE sprz2018.sprz_2018 < sprz2017.sprz_2017
"""
pd.set_option('display.max_rows', None)
pd.set_option('display.max_columns', None)
pd.set_option('display.width', 1000)

print(pd.read_sql(suppliers_2018_worse_2017, connection))

greatest_supplier_by_month = """
WITH pomocnicza AS (
    SELECT supplier, month, year, SUM(total_sales) AS calkowita_sprz 
    FROM warehouse 
    GROUP BY supplier, month, year
), 
pom2 AS (
    SELECT supplier, month, year, RANK() OVER(PARTITION BY year, month ORDER BY calkowita_sprz DESC) AS maks_sprz 
    FROM pomocnicza
) 
SELECT supplier, month, year, maks_sprz 
FROM pom2 
WHERE maks_sprz=1
"""
#print(pd.read_sql(greatest_supplier_by_month, connection))