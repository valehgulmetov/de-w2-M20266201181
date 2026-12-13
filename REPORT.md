# Həftə 2 — Hesabat · Valeh Gülmətov · ID M20266201181 · M656a

**Data:** `python gen_w2.py 20266201181` (səbəb: DECISIONS.md, Q1) → `orders_20266201181.csv`, `customers_20266201181.jsonl`.

| Cədvəl | Başlanğıc | Son | Atılan |
|---|---:|---:|---:|
| orders | **61 542** | **60 434** | 1 108 (1.80%) |
| customers | **2 199** | **2 181** | 18 |

## 1. İlk baxışda 3 şübhəli məqam
1. `amount` sütununda 183 `N/A` (pandas onu səssizcə NaN edir) və 320 mənfi dəyər var. Max 172 190.00-dır, median isə 32.98.
2. `city` sütununda 4 şəhər 11 fərqli yazılışla gəlir (`BAKU`, `' Bakı '`, `Gence`, `Sumgait`…). `status`-da `completed` və `Completed` ayrı dəyərlər kimi sayılır.
3. 361 tam təkrar sifariş sətri, 18 təkrar `customer_id`. 121 sifarişin tarixi 15.03.2027-dir.

## 2. Altı keyfiyyət ölçüsü (cleaning_log.csv)

| Ölçü | Mənim datamda problem | Say | Nə etdim |
|---|---|---:|---|
| Tamlıq | `amount = 'N/A'` / boş `email` | 182 / 97 | sildim / saxladım |
| Unikallıq | təkrar sifariş / təkrar müştəri | 361 / 18 | birincisini saxladım |
| Düzgünlük | mənfi `amount` | 317 | sildim |
| Ardıcıllıq | şəhər yazılışı / `Completed` / 3 telefon formatı | 1 311 / 15 098 / 2 181 | standartlaşdırdım |
| Vaxtında olma | 2027 tarixi (dövr 2026-dır) | 118 | sildim |
| Dəqiqlik | ×500 şişirdilmiş məbləğ / müştərisi olmayan sifariş | 130 / 846 | karantin / "Naməlum" |

Bütün 6 ölçüdə problem tapıldı. Xamdakı rəqəmlər (183, 320, 121) cədvəldəkindən böyükdür, çünki təkrar sətirlər əvvəlcə silinir: 1 N/A, 3 mənfi və 3 gələcək tarixli sətir dublikat idi.

## 3. Atılan sətir qrupları və səbəbləri
- **361 dublikat.** Bütün 5 sütun eynidir. Saxlasaydım, gəlir iki dəfə sayılardı.
- **182 N/A.** Məbləği olmayan sifariş gəlirə yazıla bilməz. Median (32.98) ilə doldursaydım, 6 000-ə yaxın uydurma gəlir yaranardı.
- **317 mənfi.** Datada "refund" statusu yoxdur, 155-i hətta `completed`-dir. Deməli bu qaytarma deyil, xətadır.
- **130 outlier.** Silinmədi, `results/outliers_quarantine.csv` faylına köçürüldü. Səbəb aşağıda.
- **118 gələcək tarix.** Hamısı eyni gündür (15.03.2027), yəni sistem xətası.

## 4. Outlier-lər: niyə saxlamadım
Normal məbləğlərin maksimumu **795.73**-dür, növbəti dəyər isə **2 055.57**. Arada boş zolaq var, ona görə həddi 1 000 qoydum. Bu 130 sətir (sətirlərin 0.2%-i) bütün məbləğin **53.9%**-ni təşkil edirdi. Onlardan 63-ü `completed`-dir və tamamlanmış gəliri **1 672 180** artırardı, halbuki bütün təmiz gəlir 1 379 832.58-dir. Bu dəyərlərin 500-ə bölünəndə normal paylanmaya düşdüyünü gördüm. Amma bölməyi seçmədim: əmsalı mən təxmin etmişəm, mənbədən gəlmir. Ona görə sətirləri atmadım, karantinə çıxardım, yoxlanılandan sonra geri qaytarıla bilərlər.

## 5. Birləşdirmə
`merge(validate="many_to_one", indicator=True)`. Xam müştəri cədvəli ilə `validate` **MergeError** verdi ("keys are not unique"), ona görə əvvəlcə 18 dublikat silindi.
Nəticə: both = **59 588**, left_only = **846** (1.40%), right_only = 0. Tapılmayan `customer_id`-lər 2182–2211 aralığındadır, cədvəldə isə max 2181-dir. Bu 846 sifarişi **silmədim**, `city = "Naməlum"` yazdım. Onların tamamlanmış gəliri 18 424.90-dır, bu real satışdır, sadəcə şəhəri məlum deyil.
Dublikat müştərini silməsəydim, birləşmədən sonra sətir sayı 60 434-dən 60 934-ə çıxardı (+500), tamamlanmış gəlir isə **+10 958.25** çox görünərdi.

## 6. Analitik nəticələr
- **(a) Pivot:** `results/pivot_city_month_pandas.csv`, 5 şəhər × 12 ay. Tamamlanmış gəlir cəmi **1 379 832.58**.
- **(b)** 1-ci və 2-ci sifariş arasındakı günlərin medianası **9.0 gündür** (2 181 müştəri, orta 12.9).
- **(c)** Ən gəlirli şəhər **Bakı**dır (345 597.44), ən gəlirli ay **iyun** (119 375.71). Ən gəlirli şəhər×ay xanası **Lənkəran, dekabr**dır (32 167.24).

## 7. pandas və Polars
Təmizləmə və 4(a) pivotu iki üsulla eyni nəticə verdi: `assert_frame_equal` keçdi, maksimal fərq 0.
| | 1 | 2 | 3 | Orta |
|---|---:|---:|---:|---:|
| pandas | 0.195 | 0.188 | 0.192 | **0.192 s** |
| Polars lazy | 0.031 | 0.030 | 0.035 | **0.032 s** |

Mənim datamda Polars **5.9 dəfə** sürətlidir. `explain()` çıxışında (`results/polars_explain.txt`) optimallaşdırıcının etdiyi dəyişikliklər görünür:
- `amount >= 0` və `<= 1000` filtrləri bir `FILTER`-də birləşib, `is_not_null()` isə artıq kimi atılıb.
- Müştəri faylından yalnız 2/4 sütun oxunur (`PROJECT 2/4 COLUMNS`).
- `status` filtri join-dən əvvələ keçirilib.

**Məsləhətlərdən öyrəndiklərim:**
- `head(5)`-də heç bir problem görünmədi, `sample(15, random_state=1)` isə dərhal 4 `Completed` göstərdi.
- `' Bakı '.encode()` göstərdi ki, ekranda eyni görünən dəyərin baytları fərqlidir (boşluqlar).
- Dublikat müştəri gəlir hesabatını sakitcə 10 958.25 şişirdir.

Rəqəmlər bu kompüterdə alınıb: `src/*.py`, ekranlar `screenshots/` qovluğundadır.
