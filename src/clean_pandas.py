"""Addım 2: pandas ilə təmizləmə + cleaning_log.csv.

Hər addım ayrıca funksiyadır: (df, log) -> df. Ardıcıllıq vacibdir:
əvvəl dublikatlar, sonra tiplər, sonra dəyər qaydaları.
"""
import unicodedata

import pandas as pd

from common import CUSTOMERS, DATA, ORDERS, RESULTS, CleaningLog

# ---------------------------------------------------------------- müştərilər
CITY_MAP = {  # casefold + NFC + strip edilmiş yazılış -> standart ad
    "bakı": "Bakı", "baku": "Bakı", "baki": "Bakı",
    "gəncə": "Gəncə", "gence": "Gəncə", "ganja": "Gəncə",
    "sumqayıt": "Sumqayıt", "sumgait": "Sumqayıt",
    "lənkəran": "Lənkəran", "lankaran": "Lənkəran",
}


def city_key(s: str) -> str:
    return unicodedata.normalize("NFC", s).strip().casefold()


def c1_city(df, log):
    """Ardıcıllıq: 11 yazılış -> 4 şəhər."""
    n = len(df)
    new = df["city"].map(city_key).map(CITY_MAP)
    unknown = new.isna().sum()
    assert unknown == 0, f"xəritədə olmayan şəhər: {df.loc[new.isna(), 'city'].unique()}"
    changed = int((new != df["city"]).sum())
    df = df.assign(city=new)
    log.add("c1_city_standartlaşdırma", "customers", n, len(df), changed, "ardıcıllıq",
            "11 yazılış (BAKU, ' Bakı ', Gence, Sumgait...) NFC+strip+casefold ilə 4 şəhərə endirildi")
    return df


def c2_dedupe(df, log):
    """Unikallıq: eyni customer_id iki dəfə."""
    n = len(df)
    dup_id = int(df["customer_id"].duplicated().sum())
    dup_full = int(df.duplicated().sum())
    assert dup_id == dup_full, "customer_id təkrarı tam təkrar deyil — ayrıca qərar lazımdır"
    df = df.drop_duplicates(subset="customer_id", keep="first")
    log.add("c2_customer_dublikat", "customers", n, len(df), n - len(df), "unikallıq",
            f"{dup_id} customer_id iki dəfə yazılıb, bütün sahələr eynidir -> birincisi saxlanıldı")
    return df


def c3_phone(df, log):
    """Ardıcıllıq: 3 telefon formatı -> +994XXXXXXXXX."""
    n = len(df)
    digits = df["phone"].str.replace(r"\D", "", regex=True)
    norm = "+994" + digits.str.replace(r"^(994|0)", "", regex=True)
    assert norm.str.fullmatch(r"\+994\d{9}").all()
    changed = int((norm != df["phone"]).sum())
    df = df.assign(phone=norm)
    log.add("c3_telefon_format", "customers", n, len(df), changed, "ardıcıllıq",
            "'+994 50 ...', '050-...', '(055) ...' -> +994XXXXXXXXX")
    return df


def c4_email_check(df, log):
    """Tamlıq: email boşdur — silmirik, yalnız qeyd edirik."""
    n = len(df)
    missing = int(df["email"].isna().sum())
    log.add("c4_email_boş_saxlanıldı", "customers", n, len(df), missing, "tamlıq",
            f"{missing} müştərinin emaili yoxdur; gəlir analizinə təsir etmir -> saxlanıldı")
    return df


CUSTOMER_STEPS = [c1_city, c2_dedupe, c3_phone, c4_email_check]


def clean_customers(log):
    df = pd.read_json(CUSTOMERS, lines=True)
    for step in CUSTOMER_STEPS:
        df = step(df, log)
    return df


# ---------------------------------------------------------------- sifarişlər
def o1_dedupe(df, log):
    """Unikallıq: eyni sifariş sətri iki dəfə yazılıb."""
    n = len(df)
    dup_full = int(df.duplicated().sum())
    dup_id = int(df["order_id"].duplicated().sum())
    assert dup_full == dup_id, "order_id təkrarı tam təkrar deyil"
    df = df.drop_duplicates()
    log.add("o1_sifariş_dublikat", "orders", n, len(df), n - len(df), "unikallıq",
            f"{dup_full} sətir bütün sütunları ilə təkrardır (eyni order_id) -> silindi")
    return df


def o2_amount_na(df, log):
    """Tamlıq/düzgünlük: amount = 'N/A' — məbləğsiz sifariş gəlirə yazıla bilməz."""
    n = len(df)
    num = pd.to_numeric(df["amount"], errors="coerce")
    bad = num.isna()
    values = df.loc[bad, "amount"].unique().tolist()
    df = df.loc[~bad].assign(amount=num[~bad].astype("float64"))
    log.add("o2_amount_N/A_silindi", "orders", n, len(df), int(bad.sum()), "tamlıq",
            f"amount ədəd deyil ({values}); doldurmaq (median) gəliri uydurmaq olardı -> silindi")
    return df


def o3_negative(df, log):
    """Düzgünlük: mənfi məbləğ. Status-da 'refund' yoxdur, ona görə qaytarma deyil, xətadır."""
    n = len(df)
    neg = df["amount"] < 0
    by_status = df.loc[neg, "status"].str.lower().value_counts().to_dict()
    df = df.loc[~neg]
    log.add("o3_mənfi_məbləğ_silindi", "orders", n, len(df), int(neg.sum()), "düzgünlük",
            f"amount < 0, status bölgüsü {by_status} — qaytarma statusu yoxdur -> silindi")
    return df


OUTLIER_LIMIT = 1000.0  # datada 796.29 ilə 2 056 arasında boşluq var (DECISIONS.md, Q4)


def o4_outlier(df, log):
    """Dəqiqlik: ~500 dəfə şişirdilmiş məbləğlər. Silinmir, karantinə çıxarılır."""
    n = len(df)
    out = df["amount"] > OUTLIER_LIMIT
    normal_max = df.loc[~out, "amount"].max()
    out_min = df.loc[out, "amount"].min()
    share = df.loc[out, "amount"].sum() / df["amount"].sum()
    df.loc[out].to_csv(RESULTS / "outliers_quarantine.csv", index=False)
    df = df.loc[~out]
    log.add("o4_outlier_karantin", "orders", n, len(df), int(out.sum()), "dəqiqlik",
            f"amount > {OUTLIER_LIMIT:.0f}: normal max {normal_max:.2f}, outlier min {out_min:.2f}; "
            f"bu {int(out.sum())} sətir ümumi məbləğin {share:.1%}-i idi -> results/outliers_quarantine.csv")
    return df


PERIOD_END = pd.Timestamp("2026-12-31")  # data 2026-cı ili əhatə edir (DECISIONS.md, Q5)


def o5_date(df, log):
    """Vaxtında olma: mətn tarixi datetime-a çevir, dövrdən kənar (2027) tarixləri at."""
    n = len(df)
    dt = pd.to_datetime(df["order_date"], format="%d.%m.%Y", errors="coerce")
    assert dt.notna().all(), "parse olunmayan tarix var"
    future = dt > PERIOD_END
    values = df.loc[future, "order_date"].value_counts().to_dict()
    df = df.assign(order_date=dt).loc[~future]
    log.add("o5_gələcək_tarix_silindi", "orders", n, len(df), int(future.sum()), "vaxtında olma",
            f"tarix 2026-dan sonradır {values}; dd.mm.yyyy formatı datetime-a çevrildi")
    return df


def o6_status(df, log):
    """Ardıcıllıq: 'Completed' və 'completed' eyni statusdur."""
    n = len(df)
    new = df["status"].str.strip().str.lower()
    changed = int((new != df["status"]).sum())
    df = df.assign(status=new.astype("category"))
    log.add("o6_status_kiçik_hərf", "orders", n, len(df), changed, "ardıcıllıq",
            f"'Completed' -> 'completed'; nəticədə {sorted(df['status'].unique().tolist())}")
    return df


ORDER_STEPS = [o1_dedupe, o2_amount_na, o3_negative, o4_outlier, o5_date, o6_status]


def read_orders():
    # keep_default_na=False: 'N/A' mətn kimi qalsın, onu özümüz sayaq
    return pd.read_csv(ORDERS, dtype={"amount": "string", "order_date": "string", "status": "string"},
                       keep_default_na=False)


def clean_orders(log):
    df = read_orders()
    for step in ORDER_STEPS:
        df = step(df, log)
    return df


def main():
    log = CleaningLog()
    customers = clean_customers(log)
    orders = clean_orders(log)
    customers.to_parquet(DATA / "customers_clean.parquet", index=False)
    orders.to_parquet(DATA / "orders_clean.parquet", index=False)
    log.save()
    print(f"\nmüştərilər: {len(customers)} sətir, sifarişlər: {len(orders)} sətir")


if __name__ == "__main__":
    main()
