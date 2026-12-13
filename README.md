# de-w2-M20266201181 — Həftə 2: çirkli datanın təmizlənməsi

```bash
python -m venv .venv && .venv\Scripts\activate
pip install -r requirements.txt
mkdir data && cd data && python ../gen_w2.py 20266201181 && cd ..
python src/explore.py          # 1. tanıma
python src/clean_pandas.py     # 2. təmizləmə -> cleaning_log.csv
python src/merge_analytics.py  # 3-4. birləşdirmə və analitika
python src/polars_lazy.py      # 5. Polars lazy, müqayisə, vaxt, explain()
python src/tips.py             # məsləhətlər
```

[REPORT.md](REPORT.md) · [DECISIONS.md](DECISIONS.md) · [cleaning_log.csv](cleaning_log.csv) · [AI_USAGE.md](AI_USAGE.md) · `screenshots/`
