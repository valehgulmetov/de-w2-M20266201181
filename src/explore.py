"""Addım 1: tanıma — shape, info(), isna().sum(), value_counts().

İstifadə: python src/explore.py [orders|customers|all]
"""
import sys

import pandas as pd

from common import CUSTOMERS, ORDERS

pd.set_option("display.width", 120)
part = sys.argv[1] if len(sys.argv) > 1 else "all"

orders = pd.read_csv(ORDERS)
customers = pd.read_json(CUSTOMERS, lines=True)


def show(name, df, col):
    print(f"===== {name}: shape={df.shape}")
    df.info(memory_usage=False)
    print(f"\n{name}.isna().sum(): {df.isna().sum().to_dict()}")
    print(f"\n{name}.{col}.value_counts():")
    print(df[col].map(repr).value_counts().to_string())


if part in ("orders", "all"):
    show("orders", orders, "status")

if part in ("customers", "all"):
    show("customers", customers, "city")
    amount = pd.to_numeric(orders["amount"], errors="coerce")
    raw = pd.read_csv(ORDERS, dtype=str, keep_default_na=False)["amount"]
    print("\nŞübhəli məqamlar:")
    print(f" 1) amount: boş {amount.isna().sum()} (faylda {raw[pd.to_numeric(raw, errors='coerce').isna()].unique().tolist()}"
          f" — pandas bunu NaN edir), mənfi {int((amount < 0).sum())}, "
          f"max {amount.max():,.2f} (median {amount.median():.2f})")
    print(f" 2) Bir şəhər bir neçə yazılışla: {customers['city'].nunique()} fərqli dəyər; status-da "
          f"'completed' və 'Completed' ayrıdır")
    print(f" 3) Dublikatlar: orders {orders.duplicated().sum()} tam təkrar sətir, customers "
          f"{customers['customer_id'].duplicated().sum()} təkrar customer_id; "
          f"order_date mətndir, 2027 ili: {orders['order_date'].str.endswith('2027').sum()}")
