# Curation of English attributes (work in progress)

English concept names for JNHI_Drug are built from curated parts, RxNorm style, e.g.
`aripiprazole 6 MG Oral Tablet [Abilify]`. Only the parts are curated by hand; the names are generated.
The same parts (ingredient, strength, dose form, brand name, manufacturer) are the input for the
Vocabulary Team's LLM-supported pilot (OHDSI/Vocabulary-v5.0#1320).

## Pipeline

1. `scripts/xlsx2tsv.py <xlsx files>`: the MHLW files to one TSV (standard library only)
2. `scripts/parse.py <all.tsv>`: normalizes the text (NFKC) and parses each row into
   dose form (from keywords in the product name), strength amounts, unit of pricing, maker label (「」)
   and brand stem
3. `scripts/build.py <parsed.tsv> <out_dir>`: applies the dictionaries and writes
   `jnhi_drug_en.tsv` (English attributes and concept_name per code), `concept_manual.tsv` and `issues.tsv`

When several codes would get the same name and come from different companies, `by <company>` is appended
(RxNorm Extension style). 389 names are still shared by more than one code (921 codes), mostly product
variants that the parsed attributes do not tell apart (peritoneal dialysis formulas, allergen extracts).

## Naming rules for ingredients

- RxNorm (US) names, lowercase: `acetaminophen`, `albuterol sulfate`, `cyclosporine`, `mesylate`.
  When the INN/JAN name differs, it is kept in the note (`INN/JAN: ...`).
- The salt, ester or hydrate stated in the Japanese name is kept; combinations are joined with ` / `.
- (遺伝子組換え) → `(genetical recombination)`; biosimilars → `[<inn> biosimilar N]`.
- Kampo extracts: Hepburn romanization + `extract` (`goreisan extract`).
- Crude drugs: English pharmacopoeia-style names (`ephedra herb`); Latin names only in the note.
- Radiopharmaceuticals: RxNorm style (`technetium Tc-99m sestamibi`, `fluciclovine F-18`).
- Drafted by the contributor with an LLM from general knowledge, without copying from
  KEGG, JAPIC or other databases with restrictive terms. Rows marked `low` are guesses.

## Dictionaries (`dict/`)

| File | Content | Status |
|---|---|---|
| `dose_forms.tsv` | Japanese dose-form keyword → English dose form (RxNorm dose form names where one fits) | draft |
| `ingredients.tsv` | 成分名 (as listed, 2,727 strings) → English ingredient name, with confidence and note | draft: needs review of `low` (154) and `medium` (413) |
| `manufacturers.tsv` | メーカー名 (315) → English company name (company's own English name, no legal suffix) | draft: review `low` (37) and `medium` (55) |
| `maker_labels.tsv` | Maker label in 「」 of generic product names (226) → English label, `is_maker` flag | draft: review `low` (23) and `medium` (42) |
| `brands.tsv` | Brand stem (3,384) → romanized brand name, `is_brand` flag | draft: review `low` (188+) and `medium` (698+) |
| `overrides.tsv` | Per-code fixes for strength, dose form, brand, ingredient or the whole name | hand-made (63 codes) |

Coverage on the 2026-12-04 list (12,588 rows): every code gets an English name with no open issue
(dose form, strength, ingredient and brand all resolved, with `overrides.tsv` for kits, blood products and the like).

## Output (`out/`)

- `jnhi_drug_en.tsv`: one row per code: ingredient_en, strength_en, dose_form_en, brand_en, manufacturer_en,
  maker_label_en, concept_name, product_ja. This is the input proposed for the Vocabulary Team's pilot.
- `concept_manual.tsv`: rows for the concept_manual table used by `JNHI_Drug/load_stage.sql`
  (only concept_name is set; `X` keeps standard_concept and invalid_reason from load_stage).

The English names are translations by the contributor, not official MHLW translations.
Source data: 厚生労働省「薬価基準収載品目リスト」, used under the Public Data License 1.0 (PDL1.0).
