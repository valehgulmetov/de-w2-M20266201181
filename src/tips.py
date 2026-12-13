"""Maraqlı məsləhətlər: sample, describe, unicode, dublikat müştərinin təsiri."""
import unicodedata

import pandas as pd

import clean_pandas as cp
from common import CUSTOMERS, DATA, ORDERS

pd.set_option("display.width", 140)

orders = pd.read_csv(ORDERS, dtype={"amount": "string"}, keep_default_na=False)
print("1) head() aldadır — sample(15, random_state=1):")
s = orders.sample(15, random_state=1)
print(s.to_string(index=False, max_rows=15))
print(f"   head(5)-də problem: {orders.head(5).duplicated().any() or orders.head(5)['amount'].eq('N/A').any()}, "
      f"sample(15)-də: N/A={int(s['amount'].eq('N/A').sum())}, 'Completed'={int(s['status'].eq('Completed').sum())}")

print("\n2) describe(include='all') — amount:")
num = pd.to_numeric(orders["amount"], errors="coerce")
print(num.describe().round(2).to_string())

print("\n3) unicodedata: eyni görünən, fərqli baytlar")
cities = pd.read_json(CUSTOMERS, lines=True)["city"].unique()
print(f"   datadakı {len(cities)} şəhər yazılışının hamısı NFC-dir: "
      f"{all(unicodedata.is_normalized('NFC', c) for c in cities)}")
for c in ["Bakı", " Bakı ", "baki", "BAKU"]:
    print(f"   {c!r:<9} -> {c.encode()}")
print("   ekranda 'Bakı' və ' Bakı ' oxşardır, amma baytları fərqlidir -> strip(); 'ı' (c4 b1) ≠ 'i' -> xəritə")
print(f"   'BAKU' və 'Bakı' casefold: {'BAKU'.casefold()!r} vs {'Bakı'.casefold()!r} -> xəritə lazımdır")

print("\n4) Dublikat müştəri gəlir hesabatını necə dəyişir?")
o = pd.read_parquet(DATA / "orders_clean.parquet")
c_clean = pd.read_parquet(DATA / "customers_clean.parquet")
c_raw = pd.read_json(CUSTOMERS, lines=True)
c_raw["city"] = c_raw["city"].map(cp.city_key).map(cp.CITY_MAP)  # yalnız şəhər düzəldilir, dublikat qalır
good = o.merge(c_clean[["customer_id", "city"]], on="customer_id", how="left")
bad = o.merge(c_raw[["customer_id", "city"]], on="customer_id", how="left")  # validate yoxdur!
rev = lambda d: d.loc[d["status"] == "completed", "amount"].sum()
dup_ids = c_raw.loc[c_raw["customer_id"].duplicated(), "customer_id"]
print(f"   validate-siz birləşmə: {len(good)} -> {len(bad)} sətir (+{len(bad) - len(good)})")
print(f"   tamamlanmış gəlir: {rev(good):,.2f} -> {rev(bad):,.2f} (+{rev(bad) - rev(good):,.2f}), "
      f"{len(dup_ids)} dublikat müştərinin sifarişləri iki dəfə sayılır")
