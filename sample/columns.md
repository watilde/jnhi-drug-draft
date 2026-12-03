# Columns of `jnhi_drug_sample.csv`

The CSV is an extract of the MHLW 薬価基準収載品目リスト (NHI drug price list), as of 2026-12-04.
MHLW publishes it as four Excel files, one per category, with the same 15 columns (A–O) in each:

| File | Category | Rows (whole list) |
|---|---|---|
| tp20261204-01_01.xlsx | 内用薬 (oral) | 7,175 |
| tp20261204-01_02.xlsx | 注射薬 (injection) | 3,517 |
| tp20261204-01_03.xlsx | 外用薬 (topical) | 1,868 |
| tp20260401-01_04.xlsx | 歯科用薬剤 (dental; updated less often) | 28 |
| **Total** | | **12,588** |

There is one row per listed product (one row per code). The CSV column names are English names that I added.
The values are left exactly as published: Japanese text with full-width characters, for example `１ｍｇ１錠` = "1 mg 1 tablet".
The only change is that floating-point noise in the price was rounded.
Columns E–G have no header in the source; their meaning is inferred from the values.

| CSV column | Src | Original header (JA) | Meaning | Values / notes |
|---|---|---|---|---|
| `category` | A | 区分 | Category | `内用薬` oral, `注射薬` injection, `外用薬` topical, `歯科用薬剤` dental |
| `drug_code` | B | 薬価基準収載医薬品コード | **MHLW drug price listing code**, the proposed concept_code | 12 characters, unique within the list. See *Code structure* below |
| `ingredient_name` | C | 成分名 | Ingredient(s), Japanese nonproprietary name (JAN) | Combination products join ingredients with `・`, e.g. `リドカイン塩酸塩・アドレナリン` (lidocaine hydrochloride / epinephrine) |
| `strength` | D | 規格 | Strength and unit of pricing | Free text, e.g. `２５ｍｇ１錠` (25 mg per tablet), `１％５ｍＬ１管` (1 %, 5 mL per ampoule), `２５０国際単位１瓶（溶解液付）` (250 IU per vial, with diluent). The price in `price` is per this unit |
| `jp_flag` | E | *(none)* | Listed in the Japanese Pharmacopoeia (日本薬局方) | `局` or empty |
| `narcotic_flag` | F | *(none)* | Narcotic (麻薬) | `麻` or empty |
| `asterisk_flag` | G | *(none)* | **Meaning not confirmed yet** | `※` or empty. All 99 such rows are pharmacopoeia products whose product name carries the maker in brackets, e.g. `アスピリン（山善）` |
| `product_name` | H | 品名 | Product name as listed (brand or generic product name) | For unified-name listings this is the generic name itself, e.g. `ブロモバレリル尿素` |
| `manufacturer` | I | メーカー名 | Marketing company | **Empty for unified-name listings (統一名収載品)**, where one code covers products from several companies (1,591 rows) |
| `generic_flag` | J | 診療報酬において加算等の算定対象となる後発医薬品 | Generic drug that counts toward generic-use incentives in the fee schedule | `後発品` generic; `★` generic priced the same as or higher than its brand (in every ★ row where a brand of the same strength exists, the price is ≥ that brand's price; to confirm against MHLW notes) |
| `brand_flag` | K | 先発医薬品 | Originator (brand) drug | `先発品` originator, `準先発品` quasi-originator (older product treated as an originator) |
| `brand_with_generic_flag` | L | 同一剤形・規格の後発医薬品がある先発医薬品 | Originator for which a generic of the same form and strength exists | `○` or empty |
| `price` | M | 薬価 | NHI price in JPY per the unit in `strength` | Numeric |
| `transitional_expiry` | N | 経過措置による使用期限 | Date until which a delisted product may still be used (transitional measure) | Japanese era date, e.g. `R9.3.31まで` = until 2027-03-31 (Reiwa 9 = 2027) |
| `remarks` | O | 備考 | Remarks | e.g. `R8.12.4収載` = newly listed on 2026-12-04; `R8.11.1新薬価適用` = new price from 2026-11-01 |
| `source_file` | – | – | File the row was taken from (added by me) | |

## English version: `jnhi_drug_sample_en.csv`

This file has the same rows and columns as the Japanese CSV, with every value translated to English:
- `category`: Oral / Injection / Topical / Dental.
- Flags: `JP`, `Narcotic`, `Asterisk`, `Generic`, `Generic (star)`, `Originator`, `Quasi-originator`, `Yes`.
- Japanese era dates converted to ISO dates. Remarks read `Listed YYYY-MM-DD` or `New price from YYYY-MM-DD`; transitional expiry reads `Until YYYY-MM-DD`.
- Ingredients use English JAN names, joined with ` / ` for combination products.
- Strength is rewritten as `<amount> x 1 <unit>` (管 = ampoule, 瓶 = vial for injections / bottle for others, 筒 = syringe).
- Product and company names are romanized.

The translation is a first draft made for this sample, not an official MHLW translation.
In particular, brand-name romanizations need checking against each company's own English name.
Defining a repeatable rule for this is part of the curation work.

## Code structure (`drug_code`)

The 12 characters break down as follows (example `6131001M1088`):

| Pos | Length | Meaning | Example |
|---|---|---|---|
| 1–4 | 4 | Therapeutic category (薬効分類) | `6131` |
| 5–7 | 3 | Route of administration and ingredient | `001` |
| 8 | 1 | Dosage form (letter) | `M` |
| 9 | 1 | Strength number within the category | `1` |
| 10–11 | 2 | Brand number | `08` |
| 12 | 1 | Check digit | `8` |

For unified-name listings, the brand number refers to the unified listing, not to an individual manufacturer's product.

## What the sample covers

There are 43 rows, chosen to cover:
- All four categories.
- Unified-name listings (empty `manufacturer`) and brand listings.
- Originators (`先発品`, `準先発品`) and generics (`後発品`, `★`).
- `○`, narcotics (`麻`), `※` and combination products.
- Products under a transitional measure, recent listings and price changes.

## Planned English attributes (not yet in the sample)

For the pilot, I plan to add curated English columns such as:
- Ingredient(s), using English JAN or INN names.
- Strength value and unit.
- Dose form.
- Brand name (romanized).
- Manufacturer (romanized).

Feedback on the preferred format is welcome.

Source: 厚生労働省「薬価基準収載品目リスト」, https://www.mhlw.go.jp/topics/2026/04/tp20260401-01.html,
used under the Public Data License 1.0 (PDL1.0). Extracted and annotated by the contributor.
