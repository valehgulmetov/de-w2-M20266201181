"""Addım 3-4: birləşdirmə (validate + indicator) və analitik cədvəllər."""
import pandas as pd

from common import DATA, RESULTS

UNKNOWN_CITY = "Naməlum"
pd.set_option("display.width", 160)
pd.set_option("display.float_format", "{:,.2f}".format)


def merge(orders, customers):
    m = orders.merge(customers[["customer_id", "city"]], on="customer_id", how="left",
                     validate="many_to_one", indicator=True)
    return m


def city_month_pivot(m):
    done = m[m["status"] == "completed"]
    return (done.assign(month=done["order_date"].dt.month)
                .pivot_table(index="city", columns="month", values="amount",
                             aggfunc="sum", fill_value=0.0)
                .round(2))


def median_days_1st_2nd(m):
    known = m[m["_merge"] == "both"].sort_values(["customer_id", "order_date", "order_id"])
    known = known.assign(rank=known.groupby("customer_id").cumcount())
    first_two = known[known["rank"] < 2].pivot(index="customer_id", columns="rank", values="order_date")
    gaps = (first_two[1] - first_two[0]).dt.days.dropna()
    return gaps


def main():
    orders = pd.read_parquet(DATA / "orders_clean.parquet")
    customers = pd.read_parquet(DATA / "customers_clean.parquet")

    # Müştəri cədvəli əvvəl təmizlənməlidir: dublikatlı cədvəllə validate xəta verir
    raw_c = pd.read_json(DATA / f"customers_{20266201181}.jsonl", lines=True)
    try:
        merge(orders, raw_c)
    except pd.errors.MergeError as e:
        print(f"Xam customers ilə validate='many_to_one': MergeError — {str(e).splitlines()[0]}")

    m = merge(orders, customers)
    counts = m["_merge"].value_counts()
    orphans = m[m["_merge"] == "left_only"]
    print(f"\nindicator: both={counts['both']}, left_only={counts['left_only']}, right_only={counts['right_only']}")
    print(f"Müştərisi tapılmayan sifariş: {len(orphans)} "
          f"({len(orphans) / len(m):.2%}), customer_id aralığı {orphans['customer_id'].min()}–"
          f"{orphans['customer_id'].max()} (cədvəldə max {customers['customer_id'].max()})")
    print(f"Onların tamamlanmış gəliri: {orphans.loc[orphans['status'] == 'completed', 'amount'].sum():,.2f}")
    m["city"] = m["city"].fillna(UNKNOWN_CITY)
    m.to_parquet(DATA / "orders_merged.parquet", index=False)

    pivot = city_month_pivot(m)
    pivot.to_csv(RESULTS / "pivot_city_month_pandas.csv")
    print("\n(a) Şəhər x ay gəliri (yalnız completed):")
    print(pivot.to_string())

    gaps = median_days_1st_2nd(m)
    print(f"\n(b) 1-ci və 2-ci sifariş arası günlərin medianası: {gaps.median():.1f} gün "
          f"({len(gaps)} müştəri, orta {gaps.mean():.1f})")

    city_tot = pivot.drop(index=UNKNOWN_CITY, errors="ignore").sum(axis=1)
    month_tot = pivot.sum(axis=0)
    cell = pivot.drop(index=UNKNOWN_CITY, errors="ignore").stack()
    best_city, best_month = cell.idxmax()
    print(f"(c) Ən gəlirli şəhər: {city_tot.idxmax()} ({city_tot.max():,.2f}); "
          f"ən gəlirli ay: {month_tot.idxmax()} ({month_tot.max():,.2f}); "
          f"ən gəlirli şəhər×ay: {best_city}, ay {int(best_month)} ({cell.max():,.2f})")
    print(f"Ümumi tamamlanmış gəlir: {pivot.values.sum():,.2f}")


if __name__ == "__main__":
    main()
