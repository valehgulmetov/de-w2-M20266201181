"""Addım 1: tanıma — shape, info(), isna().sum(), value_counts()."""
import pandas as pd

from common import CUSTOMERS, ORDERS

pd.set_option("display.width", 120)

orders = pd.read_csv(ORDERS)
customers = pd.read_json(CUSTOMERS, lines=True)

for name, df in [("orders", orders), ("customers", customers)]:
    print(f"===== {name}: shape={df.shape}")
    df.info(memory_usage=False)
    print("isna().sum():", df.isna().sum().to_dict())

print("\norders.status.value_counts():")
print(orders["status"].value_counts().to_string())
print("\ncustomers.city.value_counts():")
print(customers["city"].map(repr).value_counts().to_string())

amount = pd.to_numeric(orders["amount"], errors="coerce")
print("\nŞübhəli məqamlar:")
raw = pd.read_csv(ORDERS, dtype=str, keep_default_na=False)["amount"]
print(f" 1) amount: boş {amount.isna().sum()} (faylda {raw[pd.to_numeric(raw, errors='coerce').isna()].unique().tolist()}"
      f" — pandas bunu NaN edir), mənfi {int((amount < 0).sum())}, "
      f"max {amount.max():,.2f} (median {amount.median():.2f})")
print(f" 2) Bir şəhər bir neçə yazılışla: {customers['city'].nunique()} fərqli dəyər, status-da "
      f"'completed' və 'Completed' ayrıdır")
print(f" 3) Dublikatlar: orders {orders.duplicated().sum()} tam təkrar sətir, customers "
      f"{customers['customer_id'].duplicated().sum()} təkrar customer_id; "
      f"order_date mətn kimidir, 2027 ili: {orders['order_date'].str.endswith('2027').sum()}")
