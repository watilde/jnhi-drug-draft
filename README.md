# JNHI_Drug (draft)

Working draft of a new OHDSI vocabulary for the Japanese MHLW drug price listing code
(薬価基準収載医薬品コード), discussed in https://github.com/OHDSI/Vocabulary-v5.0/issues/1320.

- vocabulary_id: `JNHI_Drug`
- vocabulary_name: `Japanese MHLW Drug Price List`

## Contents

- [`JNHI_Drug/readme.md`](JNHI_Drug/readme.md): source, licence (PDL1.0), code structure, scope
- [`JNHI_Drug/create_source_tables.sql`](JNHI_Drug/create_source_tables.sql): source table, with a description of every column of the MHLW files
- [`JNHI_Drug/load_stage.sql`](JNHI_Drug/load_stage.sql): Phase 1 load (non-standard concepts, English names from concept_manual, Japanese product name as synonym)
- [`sample/jnhi_drug_sample.csv`](sample/jnhi_drug_sample.csv): 43 rows taken from the MHLW files as published
  (Japanese, as published). Rows were picked to cover all four categories (内用薬 / 注射薬 / 外用薬 / 歯科用薬剤),
  unified-name and brand listings, brand / generic flags, narcotics, combination products, transitional measures and recent listings.
- [`sample/jnhi_drug_sample_en.csv`](sample/jnhi_drug_sample_en.csv): the same 43 rows with all values in English (draft translation)
- [`sample/columns.md`](sample/columns.md): **description of every column and of the code structure**

Source: 厚生労働省「薬価基準収載品目リスト」(tp20261204-01_01–03, tp20260401-01_04),
https://www.mhlw.go.jp/topics/2026/04/tp20260401-01.html, used under the Public Data License 1.0 (PDL1.0).
MHLW confirmed in writing (December 2026) that the drug price listing codes published on its website
have no usage restrictions and need no permission to use.
The sample is an extract; the column names are added by the contributor.

Not yet included: English names and curated attributes (ingredient, dose form, brand name, strength with units).

The source table, readme and load_stage.sql are proposed upstream in draft PR https://github.com/OHDSI/Vocabulary-v5.0/pull/1323.
