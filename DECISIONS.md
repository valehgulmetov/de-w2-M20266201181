# Qərar jurnalı · M20266201181

## Q1. Generatora hansı ID verilir
- **Seçim:** `python gen_w2.py 20266201181`, yəni ID-nin rəqəm hissəsi.
- **Rədd edilən:** `M20266201181`.
- **Niyə:** `int(sys.argv[1])` "M" hərfi ilə `ValueError` verir. 1-ci həftədə də eyni qayda ilə işlədim.

## Q2. Boş məbləğ (`N/A`, 182 sətir): silmək yoxsa doldurmaq
- **Seçim:** silmək.
- **Rədd edilən:** median (32.98) və ya orta ilə doldurmaq.
- **Niyə:** doldurmaq 182 × 32.98 ≈ 6 000 uydurma gəlir yaradardı. Sifarişin məbləği bilinmirsə, onun gəliri də bilinmir. Bu sətirlər bütün sifarişlərin 0.30%-idir, ona görə pivotu dəyişmir.

## Q3. Mənfi məbləğ (317 sətir)
- **Seçim:** silmək.
- **Rədd edilən:** `abs()` ilə müsbətə çevirmək və ya "qaytarma" kimi saxlamaq.
- **Niyə:** datada `refund` statusu yoxdur, mənfi sətirlərdən 155-i `completed`-dir. `abs()` mənim fərziyyəm olardı. Qaytarma kimi saxlasaydım, gəliri real olmayan məbləğ qədər azaldardı.

## Q4. Outlier-lər (130 sətir, > 1 000)
- **Seçim:** karantin (`results/outliers_quarantine.csv`), təmiz cədvəldən çıxarılır.
- **Rədd edilən:** (a) saxlamaq; (b) 500-ə bölmək; (c) IQR qaydası (Q3 + 1.5·IQR ≈ 113).
- **Niyə:** normal max 795.73-dür, outlier-lərin min-i isə 2 055.57, arada boşluq var. Saxlasaydım, 63 `completed` outlier gəliri 1 672 180 artırardı, bu təmiz gəlirdən çoxdur. Bölmək əmsalı mənim təxminimdir. IQR qaydası isə minlərlə normal sifarişi (lognormal quyruq) səhvən outlier sayardı.

## Q5. Gələcək tarix: hansı kəsim
- **Seçim:** 2026-12-31-dən sonrakılar atılır (118 sətir, hamısı 15.03.2027).
- **Rədd edilən:** bugünkü tarix (2026-12-13).
- **Niyə:** generator bütün 2026-cı il üçün sifariş yaradır. Bugünlə kəssəydim, əlavə 2 724 real dekabr sifarişini (14–28 dekabr) atardım.

## Q6. Müştərisi tapılmayan 846 sifariş
- **Seçim:** saxlamaq, `city = "Naməlum"`.
- **Rədd edilən:** `inner join` ilə atmaq.
- **Niyə:** məbləğ, tarix və status düzgündür, tamamlanmış gəlir 18 424.90-dır. Atsaydım, ümumi gəlir azalardı. Şəhər üzrə müqayisəyə isə "Naməlum" sətri mane olmur.

## Q7. Müştəri dublikatları
- **Seçim:** `drop_duplicates(subset="customer_id", keep="first")`, amma əvvəl 18 təkrarın hamısının **tam** təkrar olduğunu `assert` ilə yoxlayıram.
- **Rədd edilən:** dublikatları saxlayıb `validate`-siz birləşdirmək.
- **Niyə:** dublikatla birləşmə 500 sifarişi ikiqat sayır və gəliri 10 958.25 artırır.
