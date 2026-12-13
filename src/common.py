"""Ortaq parametrlər və təmizləmə jurnalı."""
import csv
from pathlib import Path

STUDENT_ID = "M20266201181"
# gen_w2.py ID-ni int() ilə oxuyur -> rəqəm hissəsi (DECISIONS.md, Q1)
SEED_ID = 20266201181

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
ORDERS = DATA / f"orders_{SEED_ID}.csv"
CUSTOMERS = DATA / f"customers_{SEED_ID}.jsonl"
RESULTS = ROOT / "results"
RESULTS.mkdir(exist_ok=True)
LOG_PATH = ROOT / "cleaning_log.csv"


class CleaningLog:
    """cleaning_log.csv: addım, əvvəl_sətir, sonra_sətir, təsir_edən_sətir, səbəb, ölçü."""

    COLS = ["addım", "cədvəl", "əvvəl_sətir", "sonra_sətir", "təsir_edən_sətir", "ölçü", "səbəb"]

    def __init__(self):
        self.rows = []

    def add(self, step, table, before, after, affected, dimension, reason):
        self.rows.append([step, table, before, after, affected, dimension, reason])
        print(f"{step:<28} {table:<10} {before:>7} -> {after:>7}  təsir: {affected:>5}  [{dimension}]")

    def save(self, path=LOG_PATH):
        with open(path, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(self.COLS)
            w.writerows(self.rows)
