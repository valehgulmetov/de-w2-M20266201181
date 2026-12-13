"""Addım 5: təmizləmə + 4(a) Polars lazy API ilə; pandas ilə müqayisə və vaxt."""
import contextlib
import io
import statistics
import time

import pandas as pd
import polars as pl

import clean_pandas as cp
import merge_analytics as ma
from common import CUSTOMERS, ORDERS, RESULTS, CleaningLog

REPEAT = 3
CITY_MAP = cp.CITY_MAP
LIMIT = cp.OUTLIER_LIMIT


def customers_lazy() -> pl.LazyFrame:
    key = (pl.col("city").str.normalize("NFC").str.strip_chars().str.to_lowercase())
    return (pl.scan_ndjson(CUSTOMERS)
              .with_columns(city=key.replace_strict(CITY_MAP))
              .unique(subset="customer_id", keep="first", maintain_order=True)
              .select("customer_id", "city"))


def orders_lazy() -> pl.LazyFrame:
    return (pl.scan_csv(ORDERS, schema_overrides={"amount": pl.String, "order_date": pl.String},
                        null_values=[])
              .unique(maintain_order=True)                                   # o1
              .with_columns(amount=pl.col("amount").cast(pl.Float64, strict=False))
              .filter(pl.col("amount").is_not_null())                        # o2
              .filter(pl.col("amount") >= 0)                                 # o3
              .filter(pl.col("amount") <= LIMIT)                             # o4
              .with_columns(order_date=pl.col("order_date").str.to_date("%d.%m.%Y"))
              .filter(pl.col("order_date") <= pl.date(2026, 12, 31))         # o5
              .with_columns(status=pl.col("status").str.strip_chars().str.to_lowercase()))  # o6


def pivot_lazy() -> pl.LazyFrame:
    return (orders_lazy()
              .join(customers_lazy(), on="customer_id", how="left", validate="m:1")
              .with_columns(city=pl.col("city").fill_null(ma.UNKNOWN_CITY))
              .filter(pl.col("status") == "completed")
              .group_by("city", pl.col("order_date").dt.month().alias("month"))
              .agg(pl.col("amount").sum()))


def run_polars() -> pd.DataFrame:
    long = pivot_lazy().collect()
    wide = long.pivot(on="month", index="city", values="amount", sort_columns=True).fill_null(0.0)
    df = wide.to_pandas().set_index("city").sort_index()
    df.columns = df.columns.astype(int)
    return df.round(2)


def run_pandas() -> pd.DataFrame:
    with contextlib.redirect_stdout(io.StringIO()):
        log = CleaningLog()
        c = cp.clean_customers(log)
        o = cp.clean_orders(log)
    m = ma.merge(o, c)
    m["city"] = m["city"].fillna(ma.UNKNOWN_CITY)
    return ma.city_month_pivot(m)


def bench(fn):
    times = []
    for _ in range(REPEAT):
        t0 = time.perf_counter()
        fn()
        times.append(time.perf_counter() - t0)
    return statistics.mean(times), times


def main():
    p_pd, p_pl = run_pandas(), run_polars()
    p_pd.columns = p_pd.columns.astype(int)
    p_pd.columns.name = p_pl.columns.name = None
    p_pd.index.name = p_pl.index.name = "city"
    diff = (p_pd - p_pl).abs().to_numpy().max()
    print(f"pandas və Polars pivotu: forma {p_pd.shape} / {p_pl.shape}, maksimal fərq {diff:.2e}")
    pd.testing.assert_frame_equal(p_pd, p_pl, check_dtype=False, atol=0.01)
    print("assert_frame_equal: nəticələr eynidir (OK)")
    p_pl.to_csv(RESULTS / "pivot_city_month_polars.csv")

    t_pd, all_pd = bench(run_pandas)
    t_pl, all_pl = bench(run_polars)
    print(f"\npandas : {t_pd:.3f} s  (ölçmələr: {', '.join(f'{t:.3f}' for t in all_pd)})")
    print(f"Polars : {t_pl:.3f} s  (ölçmələr: {', '.join(f'{t:.3f}' for t in all_pl)})")
    print(f"Polars pandas-dan {t_pd / t_pl:.1f} dəfə sürətlidir")
    pd.DataFrame({"pandas_s": all_pd, "polars_s": all_pl}).to_csv(RESULTS / "timing.csv", index=False)

    plan = pivot_lazy().explain(optimized=True)
    (RESULTS / "polars_explain.txt").write_text(plan, encoding="utf-8")
    print("\nexplain(optimized=True) -> results/polars_explain.txt  (göstərmək: python src/polars_lazy.py explain)")


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["explain"]:
        print("pivot_lazy().explain(optimized=True):")
        print(pivot_lazy().explain(optimized=True))
    else:
        main()
