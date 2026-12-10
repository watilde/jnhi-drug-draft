# Curation of English attributes (work in progress)

English concept names for JNHI_Drug are built from curated parts, RxNorm style, e.g.
`aripiprazole 6 MG Oral Tablet [Abilify]`. Only the parts are curated by hand; the names are generated.
The same parts (ingredient, strength, dose form, brand name, manufacturer) are the input for the
Vocabulary Team's LLM-supported pilot (OHDSI/Vocabulary-v5.0#1320).

## Pipeline

1. `scripts/xlsx2tsv.py <xlsx files>`: the MHLW files to one TSV (standard library only)
2. `scripts/parse.py <all.tsv>`: normalizes the text (NFKC) and parses each row into
   dose form (from keywords in the product name), strength amounts, unit of pricing and maker label (「」)

## Dictionaries (`dict/`)

| File | Content | Status |
|---|---|---|
| `dose_forms.tsv` | Japanese dose-form keyword → English dose form (RxNorm dose form names where one fits) | draft |
| `ingredients.tsv` | JAN (Japanese) → English ingredient name | to do |
| `manufacturers.tsv` | Company name → English company name | to do |
| `brands.tsv` | Brand name stem → romanized brand name | to do |

Coverage on the 2026-12-04 list (12,588 rows): dose form found for 99%, strength parsed for 99%.
The rest (kits, blood products, special units such as JAU or IR) will get per-code overrides.

The English names are translations by the contributor, not official MHLW translations.
Source data: 厚生労働省「薬価基準収載品目リスト」, used under the Public Data License 1.0 (PDL1.0).
