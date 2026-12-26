<div dir="rtl" align="right">

# برنامه‌های کتاب «مسیریابی وسایل نقلیه»

[![tests](https://github.com/mohammadf16/Book/actions/workflows/tests.yml/badge.svg)](https://github.com/mohammadf16/Book/actions/workflows/tests.yml)

این مخزن همراهِ درسنامه‌ی فارسی **مسیریابی وسایل نقلیه: مدل‌سازی، الگوریتم و پیاده‌سازی** (عنوان موقت) است. هر برنامه‌ای که در کتاب چاپ شده، نسخه‌ی کامل و اجراشدنی‌اش این‌جاست؛ همراه با خروجی چاپ‌شده، داده‌ها، گواهی‌های بهینگی و آزمون‌هایی که درستی همه را می‌سنجند.

پرسش اصلی کتاب ساده است: چند خودرو، چند مشتری و یک انبار داریم؛ **کدام خودرو پیش کدام مشتری‌ها برود و با چه ترتیبی؟** برنامه‌ها از شمارش ساده‌ی همه‌ی حالت‌ها آغاز می‌شوند و گام‌به‌گام به یک حل‌کننده‌ی دقیق می‌رسند که برای ۶۰ مشتری ثابت می‌کند برنامه‌ی بهتری وجود ندارد.

**فهرست:** [شروع سریع](#start) · [این‌جا چه هست؟](#tree) · [نقشه‌ی فصل‌ها](#chapters) · [از کجا شروع کنم؟](#paths) · [خروجی‌ها](#outputs) · [گواهی بهینگی](#proofs) · [آزمون‌ها](#tests) · [داده‌ها و مجوز](#data) · [پرسش‌های رایج](#faq)

<a name="start"></a>
## شروع سریع

به پایتون ۳.۱۳ و کتابخانه‌های رایگان فایل `requirements.txt` نیاز دارید. نسخه‌ی کتابخانه‌ها همان است که خروجی‌های کتاب با آن گرفته شده.

</div>

```bash
git clone https://github.com/mohammadf16/Book.git
cd Book
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

<div dir="rtl" align="right">

همه‌ی برنامه‌ها با یک دستور و از همین پوشه اجرا می‌شوند. نام برنامه همان است که در عنوان برنامه‌ی کتاب آمده:

</div>

```bash
python run.py                          # list of all programs
python run.py ch01_evaluate            # run one program
python run.py --compare ch12_savings   # run it and compare with the printed output
python run.py ch22_check 5             # arguments are passed on
```

<div dir="rtl" align="right">

نخستین اجرا باید این را نشان دهد. برنامه‌ی سرپرست پخش ۱۲۸ کیلومتر است و بهترین برنامه ۱۰۰ کیلومتر:

</div>

```text
dispatcher  km= 128  cost=  962  loads=[8, 10, 10]  fill=93%  km/pallet=4.57
optimal     km= 100  cost=  850  loads=[10, 10, 8]  fill=93%  km/pallet=3.57
```

<div dir="rtl" align="right">

<a name="tree"></a>
## این‌جا چه هست؟

</div>

```text
Book/
├── run.py                     run, list and compare the programs
├── requirements.txt           exact library versions
├── programs/
│   ├── README.md              what every single program does
│   ├── common/                running example (sepidar) and the ten race instances
│   ├── part1_foundations/     chapters  1-5
│   ├── part2_problems/        chapters  6-11
│   ├── part3_heuristics/      chapters 12-15
│   ├── part4_exact/           chapters 16-22
│   ├── part5_advanced/        chapters 23-28
│   ├── part6_field/           chapters 29-30
│   └── problems/              chapter  31
├── outputs/                   the outputs printed in the book
├── data/                      input files and their licences
├── proofs/                    optimality certificates of the ten race instances
└── tests/                     automated tests (pytest)
```

<div dir="rtl" align="right">

شرح یک‌خطی هر ۱۳۳ برنامه در [فهرست کامل برنامه‌ها](programs/README.md) است.

<a name="chapters"></a>
## نقشه‌ی فصل‌ها

### بخش اول: مبانی

| فصل | موضوع | برنامه‌ها |
|---|---|---|
| ۰ | پیش‌نیاز: پایتون از صفر | [`ch00_basics`](programs/part1_foundations/ch00_basics.py) [`ch00_functions`](programs/part1_foundations/ch00_functions.py) [`ch00_lists`](programs/part1_foundations/ch00_lists.py) |
| ۱ | لجستیک و مسئله‌ی مسیریابی | [`ch01_evaluate`](programs/part1_foundations/ch01_evaluate.py) [`ch01_schedule`](programs/part1_foundations/ch01_schedule.py) [`ch01_shift`](programs/part1_foundations/ch01_shift.py) |
| ۲ | گراف و پیچیدگی محاسباتی | [`ch02_bfs`](programs/part1_foundations/ch02_bfs.py) [`ch02_double`](programs/part1_foundations/ch02_double.py) [`ch02_euler`](programs/part1_foundations/ch02_euler.py) [`ch02_floyd`](programs/part1_foundations/ch02_floyd.py) [`ch02_growth`](programs/part1_foundations/ch02_growth.py) [`ch02_mst`](programs/part1_foundations/ch02_mst.py) |
| ۳ | مدل‌سازی خطی و صحیح | [`ch03_facility`](programs/part1_foundations/ch03_facility.py) [`ch03_fleet`](programs/part1_foundations/ch03_fleet.py) [`ch03_routes`](programs/part1_foundations/ch03_routes.py) [`ch03_shifts`](programs/part1_foundations/ch03_shifts.py) [`ch03_soft`](programs/part1_foundations/ch03_soft.py) |
| ۴ | دوگانی و حل برنامه‌ی خطی | [`ch04_assign`](programs/part1_foundations/ch04_assign.py) [`ch04_prices`](programs/part1_foundations/ch04_prices.py) [`ch04_sensitivity`](programs/part1_foundations/ch04_sensitivity.py) [`ch04_simplex`](programs/part1_foundations/ch04_simplex.py) [`ch04_transport`](programs/part1_foundations/ch04_transport.py) |
| ۵ | شاخه و کران، برش و گواهی بهینگی | [`ch05_atsp`](programs/part1_foundations/ch05_atsp.py) [`ch05_cover`](programs/part1_foundations/ch05_cover.py) [`ch05_knapsack`](programs/part1_foundations/ch05_knapsack.py) [`ch05_log`](programs/part1_foundations/ch05_log.py) [`ch05_mip`](programs/part1_foundations/ch05_mip.py) [`ch05_orders`](programs/part1_foundations/ch05_orders.py) |

### بخش دوم: مسئله‌های کلاسیک

| فصل | موضوع | برنامه‌ها |
|---|---|---|
| ۶ | کوتاه‌ترین مسیر | [`ch06_astar`](programs/part2_problems/ch06_astar.py) [`ch06_bellman`](programs/part2_problems/ch06_bellman.py) [`ch06_dijkstra`](programs/part2_problems/ch06_dijkstra.py) [`ch06_rcsp`](programs/part2_problems/ch06_rcsp.py) [`ch06_replace`](programs/part2_problems/ch06_replace.py) [`ch06_split`](programs/part2_problems/ch06_split.py) |
| ۷ | فروشنده‌ی دوره‌گرد: مدل و حل دقیق | [`ch07_bounds`](programs/part2_problems/ch07_bounds.py) [`ch07_heldkarp`](programs/part2_problems/ch07_heldkarp.py) [`ch07_subtour`](programs/part2_problems/ch07_subtour.py) |
| ۸ | فروشنده‌ی دوره‌گرد: روش‌های ابتکاری و کران | [`ch08_compare`](programs/part2_problems/ch08_compare.py) [`ch08_heuristics`](programs/part2_problems/ch08_heuristics.py) [`ch08_onetree`](programs/part2_problems/ch08_onetree.py) |
| ۹ | مسیریابی با ظرفیت | [`ch09_bounds`](programs/part2_problems/ch09_bounds.py) [`ch09_twoindex`](programs/part2_problems/ch09_twoindex.py) |
| ۱۰ | مسیریابی با بازه‌ی زمانی | [`ch10_insertion`](programs/part2_problems/ch10_insertion.py) [`ch10_vrptw`](programs/part2_problems/ch10_vrptw.py) |
| ۱۱ | گونه‌های دیگر مسیریابی | [`ch11_variants`](programs/part2_problems/ch11_variants.py) |

### بخش سوم: روش‌های ابتکاری

| فصل | موضوع | برنامه‌ها |
|---|---|---|
| ۱۲ | روش‌های سازنده | [`ch12_gap`](programs/part3_heuristics/ch12_gap.py) [`ch12_race`](programs/part3_heuristics/ch12_race.py) [`ch12_regret`](programs/part3_heuristics/ch12_regret.py) [`ch12_savings`](programs/part3_heuristics/ch12_savings.py) [`ch12_sweep`](programs/part3_heuristics/ch12_sweep.py) |
| ۱۳ | جست‌وجوی محلی در مسیریابی | [`ch13_local`](programs/part3_heuristics/ch13_local.py) [`ch13_race`](programs/part3_heuristics/ch13_race.py) [`ch13_segments`](programs/part3_heuristics/ch13_segments.py) |
| ۱۴ | فراابتکاری‌ها و آزمایش درست | [`ch14_anneal`](programs/part3_heuristics/ch14_anneal.py) [`ch14_genetic`](programs/part3_heuristics/ch14_genetic.py) [`ch14_ils`](programs/part3_heuristics/ch14_ils.py) [`ch14_more`](programs/part3_heuristics/ch14_more.py) [`ch14_race`](programs/part3_heuristics/ch14_race.py) [`ch14_tabu`](programs/part3_heuristics/ch14_tabu.py) |
| ۱۵ | همسایگی بزرگ تطبیقی | [`ch15_alns`](programs/part3_heuristics/ch15_alns.py) [`ch15_pool`](programs/part3_heuristics/ch15_pool.py) [`ch15_race`](programs/part3_heuristics/ch15_race.py) |

### بخش چهارم: روش‌های دقیق

| فصل | موضوع | برنامه‌ها |
|---|---|---|
| ۱۶ | آزادسازی لاگرانژی | [`ch16_facility`](programs/part4_exact/ch16_facility.py) [`ch16_gap`](programs/part4_exact/ch16_gap.py) [`ch16_prices`](programs/part4_exact/ch16_prices.py) [`ch16_qroute`](programs/part4_exact/ch16_qroute.py) [`ch16_rcsp`](programs/part4_exact/ch16_rcsp.py) |
| ۱۷ | تولید ستون | [`ch17_cutting`](programs/part4_exact/ch17_cutting.py) [`ch17_four`](programs/part4_exact/ch17_four.py) [`ch17_race`](programs/part4_exact/ch17_race.py) [`ch17_sepidar`](programs/part4_exact/ch17_sepidar.py) |
| ۱۸ | برچسب‌گذاری: موتور تولید ستون | [`ch18_hand`](programs/part4_exact/ch18_hand.py) [`ch18_label`](programs/part4_exact/ch18_label.py) [`ch18_vrptw`](programs/part4_exact/ch18_vrptw.py) |
| ۱۹ | شتاب‌دهی: از درست به سریع | [`ch19_arcs`](programs/part4_exact/ch19_arcs.py) [`ch19_bucket`](programs/part4_exact/ch19_bucket.py) [`ch19_line`](programs/part4_exact/ch19_line.py) [`ch19_speed`](programs/part4_exact/ch19_speed.py) |
| ۲۰ | برش در تولید ستون | [`ch20_cuts`](programs/part4_exact/ch20_cuts.py) [`ch20_four`](programs/part4_exact/ch20_four.py) [`ch20_hand`](programs/part4_exact/ch20_hand.py) [`ch20_rankone`](programs/part4_exact/ch20_rankone.py) |
| ۲۱ | شاخه و قیمت | [`ch21_hand`](programs/part4_exact/ch21_hand.py) [`ch21_tree`](programs/part4_exact/ch21_tree.py) |
| ۲۲ | شمارش مسیرها و گواهی بهینگی | [`ch22_check`](programs/part4_exact/ch22_check.py) [`ch22_enum`](programs/part4_exact/ch22_enum.py) [`ch22_growth`](programs/part4_exact/ch22_growth.py) [`ch22_hand`](programs/part4_exact/ch22_hand.py) |

### بخش پنجم: مسئله‌های پیشرفته

| فصل | موضوع | برنامه‌ها |
|---|---|---|
| ۲۳ | راه‌های دیگر اثبات: برش، بندرز و محدودیت | [`ch23_benders`](programs/part5_advanced/ch23_benders.py) [`ch23_branchcut`](programs/part5_advanced/ch23_branchcut.py) [`ch23_comb`](programs/part5_advanced/ch23_comb.py) [`ch23_cp`](programs/part5_advanced/ch23_cp.py) [`ch23_faces`](programs/part5_advanced/ch23_faces.py) [`ch23_models`](programs/part5_advanced/ch23_models.py) |
| ۲۴ | ساعت، ترافیک، سوخت و راننده | [`ch24_fuel`](programs/part5_advanced/ch24_fuel.py) [`ch24_goals`](programs/part5_advanced/ch24_goals.py) [`ch24_hours`](programs/part5_advanced/ch24_hours.py) [`ch24_tdvrp`](programs/part5_advanced/ch24_tdvrp.py) [`ch24_traffic`](programs/part5_advanced/ch24_traffic.py) |
| ۲۵ | کدام مشتری، کدام خیابان؟ | [`ch25_carrier`](programs/part5_advanced/ch25_carrier.py) [`ch25_choose`](programs/part5_advanced/ch25_choose.py) [`ch25_doors`](programs/part5_advanced/ch25_doors.py) [`ch25_lockers`](programs/part5_advanced/ch25_lockers.py) [`ch25_streets`](programs/part5_advanced/ch25_streets.py) |
| ۲۶ | مسیر همراه با تصمیم‌های دیگر | [`ch26_load`](programs/part5_advanced/ch26_load.py) [`ch26_location`](programs/part5_advanced/ch26_location.py) [`ch26_ride`](programs/part5_advanced/ch26_ride.py) [`ch26_same`](programs/part5_advanced/ch26_same.py) [`ch26_stock`](programs/part5_advanced/ch26_stock.py) |
| ۲۷ | برنامه برای فردایی که نمی‌دانیم | [`ch27_apriori`](programs/part5_advanced/ch27_apriori.py) [`ch27_book`](programs/part5_advanced/ch27_book.py) [`ch27_ontime`](programs/part5_advanced/ch27_ontime.py) [`ch27_robust`](programs/part5_advanced/ch27_robust.py) |
| ۲۸ | تخمین بدون حل، منطقه‌بندی و تاریخ | [`ch28_districts`](programs/part5_advanced/ch28_districts.py) [`ch28_learn`](programs/part5_advanced/ch28_learn.py) [`ch28_square`](programs/part5_advanced/ch28_square.py) |

### بخش ششم: از کلاس تا میدان

| فصل | موضوع | برنامه‌ها |
|---|---|---|
| ۲۹ | مرزهای تازه | [`ch29_charge`](programs/part6_field/ch29_charge.py) [`ch29_drone`](programs/part6_field/ch29_drone.py) [`ch29_dynamic`](programs/part6_field/ch29_dynamic.py) [`ch29_echelon`](programs/part6_field/ch29_echelon.py) [`ch29_electric`](programs/part6_field/ch29_electric.py) [`ch29_learning`](programs/part6_field/ch29_learning.py) [`ch29_stochastic`](programs/part6_field/ch29_stochastic.py) |
| ۳۰ | از کارگاه تا صنعت و پژوهش | [`ch30_bench`](programs/part6_field/ch30_bench.py) [`ch30_extract`](programs/part6_field/ch30_extract.py) [`ch30_map`](programs/part6_field/ch30_map.py) [`ch30_ortools`](programs/part6_field/ch30_ortools.py) [`ch30_pyvrp`](programs/part6_field/ch30_pyvrp.py) [`ch30_solomon`](programs/part6_field/ch30_solomon.py) |

### بخش پایانی: مسئله‌ها

| فصل | موضوع | برنامه‌ها |
|---|---|---|
| ۳۱ | شصت مسئله‌ی جامع | [`ch31_projects`](programs/problems/ch31_projects.py) |

<a name="paths"></a>
## از کجا شروع کنم؟

| اگر… | این مسیر را بروید |
|---|---|
| تازه‌کارید | `ch01_evaluate` ← `ch02_growth` ← `ch03_routes` ← `ch07_subtour` ← `ch09_twoindex` |
| برنامه‌ی خوب و سریع می‌خواهید | `ch12_savings` ← `ch13_local` ← `ch15_alns` ← `ch15_race` |
| روش دقیق را می‌خواهید | `ch16_qroute` ← `ch17_race` ← `ch18_label` ← `ch20_cuts` ← `ch22_enum` ← `ch22_check` |
| با ابزار آماده کار می‌کنید | `ch30_bench` ← `ch30_ortools` ← `ch30_pyvrp` ← `ch30_map` |

دو داده در سراسر کتاب تکرار می‌شوند تا روش‌ها مقایسه‌پذیر باشند:

- **سپیدار** (`sepidar.py`): یک شرکت پخش خیالی با هشت مشتری. آن‌قدر کوچک است که هر روش را بتوان با دست هم دنبال کرد.
- **میدان مسابقه** (`race.py`): ده نمونه‌ی ۶۰ مشتری که از فصل ۱۲ تا ۲۲ همه‌ی روش‌ها رویشان رقابت می‌کنند.

<a name="outputs"></a>
## خروجی‌ها

خروجی چاپ‌شده‌ی هر برنامه در پوشه‌ی `outputs` و با همان نام است. دستور `python run.py --compare نام` برنامه را اجرا می‌کند و آن را با کتاب می‌سنجد.

- برنامه‌هایی که **زمان اجرا** چاپ می‌کنند یا تا **مهلت زمانی** کار می‌کنند، روی رایانه‌ی شما عدد دیگری می‌دهند. این طبیعی است.
- برنامه‌هایی که از numba استفاده می‌کنند بار اول چند ثانیه صرف ترجمه به زبان ماشین می‌کنند.
- این برنامه‌ها چند دقیقه یا بیشتر طول می‌کشند: `ch14_race`، `ch15_race`، `ch19_speed`، `ch20_cuts`، `ch21_tree`، `ch22_enum` و `ch22_check` بدون شماره‌ی نمونه.

<a name="proofs"></a>
## گواهی بهینگی: ادعا نکنید، نشان بدهید

کتاب می‌گوید برنامه‌ی هر ده نمونه‌ی میدان مسابقه **بهینه** است. لازم نیست حرفش را باور کنید. پوشه‌ی `proofs` برای هر نمونه برنامه، برش‌ها و قیمت‌ها را دارد و `ch22_check` با برنامه‌ای مستقل از حل‌کننده همه را از صفر وارسی می‌کند:

</div>

```bash
python run.py ch22_check 5      # a few seconds
python run.py ch22_check        # all ten: several minutes
```

<div dir="rtl" align="right">

| نمونه | ۱ | ۲ | ۳ | ۴ | ۵ | ۶ | ۷ | ۸ | ۹ | ۱۰ |
|---|---|---|---|---|---|---|---|---|---|---|
| طول بهینه | ۱۳۰۳.۶۳ | ۱۰۵۴.۵۵ | ۱۱۳۰.۰۵ | ۱۰۰۵.۲۶ | ۱۱۴۱.۶۵ | ۱۲۱۷.۳۴ | ۱۱۱۸.۰۶ | ۱۰۳۱.۶۸ | ۱۲۰۶.۷۸ | ۱۱۲۸.۹۰ |

یک تمرین خوب: یک عدد از یکی از گواهی‌ها را عوض کنید و ببینید وارس چه می‌گوید. برنامه‌ی `ch22_enum` گواهی‌ها را از نو می‌سازد و روی همین فایل‌ها می‌نویسد؛ پیش از اجرایش یک نسخه نگه دارید.

<a name="tests"></a>
## آزمون‌ها

</div>

```bash
pytest -m "not slow"     # a few minutes
pytest                   # with the certificates of all ten instances
```

<div dir="rtl" align="right">

| آزمون | چه چیزی را می‌سنجد |
|---|---|
| پاسخ معلوم | سپیدار باید ۱۰۰ کیلومتر بدهد و با بازه‌ی زمانی ۱۰۶ |
| دو راه مستقل | برنامه‌ی پویا و شمارش کامل باید به یک عدد برسند |
| ناوردایی | با عوض کردن شماره‌ی مشتری‌ها طول برنامه نباید عوض شود |
| گواهی | گواهی درست پذیرفته و گواهی دست‌کاری‌شده رد می‌شود |
| خروجی | خروجی برنامه باید با خروجی چاپ‌شده در کتاب یکی باشد |

همین آزمون‌ها با هر تغییر در مخزن خودکار اجرا می‌شوند و نشان بالای صفحه نتیجه‌ی آخرین اجرا را نشان می‌دهد.

<a name="data"></a>
## داده‌ها و مجوز

| فایل | چیست | مجوز |
|---|---|---|
| `data/sepidar.txt` | مثال کتاب در قالب سولومون | ساختگی |
| `data/X-n101-k25.vrp` و `.sol` | نمونه‌ی استاندارد جهانی با ۱۰۰ مشتری و جواب بهینه‌اش | MIT، از مخزن PyVRP/Instances |
| `data/shiraz.json` | خیابان‌های بخشی از بافت تاریخی شیراز | ODbL 1.0، © مشارکت‌کنندگان OpenStreetMap |

بقیه‌ی داده‌ها، شرکت‌ها و سفارش‌ها **ساختگی**اند و به هیچ شرکت یا شخص واقعی تعلق ندارند. متن کامل مجوز داده‌ها در [data/LICENSES.md](data/LICENSES.md) است.

**مجوز برنامه‌ها** هنوز تعیین نشده است. تا آن زمان همه‌ی حقوق برای پدیدآورنده محفوظ است.

برای ساختن گراف خیابان‌های یک محله‌ی دیگر، از OpenStreetMap با دکمه‌ی Export یک فایل `.osm` بگیرید و این را اجرا کنید:

</div>

```bash
python run.py ch30_extract my_area.osm data/my_area.json
```

<div dir="rtl" align="right">

<a name="faq"></a>
## پرسش‌های رایج

**چرا `python programs/part3_heuristics/ch13_local.py` خطای import می‌دهد؟** برنامه‌ها تابع‌های فصل‌های قبل را با نام فرا می‌خوانند و آن فایل‌ها در پوشه‌های دیگرند. `run.py` همه‌ی پوشه‌ها را به پایتون معرفی می‌کند.

**می‌خواهم مثل کتاب همه چیز در یک پوشه باشد.** این دستور همه را در یک پوشه‌ی ساده کپی می‌کند و از آن پس `python ch12_savings.py` هم کار می‌کند:

</div>

```bash
python run.py --flat my_folder
```

<div dir="rtl" align="right">

**عددم کمی با کتاب فرق دارد.** اول ببینید برنامه زمان یا مهلت زمانی دارد یا نه. اگر ندارد، نسخه‌ی کتابخانه‌ها را با `requirements.txt` بسنجید؛ حل‌کننده‌ها میان دو جواب هم‌ارزش گاهی دیگری را برمی‌گزینند.

**کنار نام برنامه در کتاب نوشته «گزیده».** یعنی در کتاب فقط بخش اصلی چاپ شده است. فایل کامل همین‌جاست. نشانه‌هایی مانند `# [main]` در برنامه‌ها مرز همان بخش‌های چاپ‌شده‌اند.

**کنار نام برنامه در کتاب نشانه‌ی ◂ آمده است.** یعنی برای کوتاهی کتاب، آن برنامه یا آن بخش چاپ نشده و فقط خروجی‌اش آمده است. متن کامل را در همین مخزن ببینید.

**در کتاب یا برنامه‌ها خطایی دیدم.** لطفاً در بخش [Issues](https://github.com/mohammadf16/Book/issues) بنویسید: شماره‌ی فصل، نام برنامه، چیزی که انتظار داشتید و چیزی که دیدید.

</div>

---

## In English

Companion code of a Persian textbook on **vehicle routing: modelling, algorithms and implementation**. It holds the complete version of every program printed in the book, the printed outputs, the data, and machine-checkable optimality certificates for ten 60-customer instances.

- **Run:** `pip install -r requirements.txt`, then `python run.py` for the list and `python run.py ch12_savings` for one program.
- **Topics:** shortest paths, TSP, CVRP, VRPTW, savings and local search, ALNS, Lagrangian relaxation, column generation, ng-route labelling, bucket graphs, rounded capacity, subset-row and rank-1 cuts, branch-and-price, route enumeration, electric vehicles, two-echelon routing, drones, stochastic, robust and dynamic routing, Benders decomposition and branch-and-cut, time-dependent travel, driver rules, fuel, orienteering, arc routing, location-, inventory- and loading-routing, a small learned policy, CVRPLIB, OR-Tools, PyVRP and OpenStreetMap.
- **Check:** `pytest -m "not slow"` compares known answers, independent methods and the printed outputs; `python run.py ch22_check 5` verifies a proof of optimality from scratch.
- **Licences:** data licences are in [data/LICENSES.md](data/LICENSES.md); a licence for the code has not been chosen yet, so all rights are reserved for now.
