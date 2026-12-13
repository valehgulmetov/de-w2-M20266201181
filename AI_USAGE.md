# AI istifadəsi

**Alət:** Claude (Anthropic), Claude Code tətbiqi.

**Harada istifadə olunub:**
- Mühitin qurulması (venv, pandas, polars) və git.
- `src/` qovluğundakı skriptlərin ilk versiyası: təmizləmə addımları, cleaning_log, birləşdirmə, pivot, Polars lazy versiyası, benchmark.
- `REPORT.md` və `DECISIONS.md` mətninin qaralaması. Bütün rəqəmlər skriptlərin bu kompüterdəki real nəticəsidir.
- Ekran görüntüləri: skriptlər real PowerShell pəncərəsində işlədilib və pəncərənin şəkli çəkilib.

**Necə yoxladım:**
- pandas və Polars pivotlarını `assert_frame_equal` ilə müqayisə etdim.
- `cleaning_log.csv`-də `əvvəl − sonra = təsir` bərabərliyinin hər silmə addımında ödənildiyini yoxladım.
- Outlier həddini məbləğlərin sıralanmış siyahısındakı boşluğa (795.73 → 2 055.57) baxaraq seçdim.

**Müdafiədə izah etməli olduğum yerlər:**
- Hər təmizləmə funksiyası (`src/clean_pandas.py`, `c1`–`c4`, `o1`–`o6`) və addımların ardıcıllığı: niyə dublikatlar birinci silinir.
- `validate="many_to_one"` və `indicator=True`.
- Qaydalardan biri dəyişəndə (məsələn `OUTLIER_LIMIT`, `PERIOD_END` və ya N/A-nı doldurmaq) sətir sayının necə dəyişdiyi: `python src/clean_pandas.py` yenidən işlədilir.
