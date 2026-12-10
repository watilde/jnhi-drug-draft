# Curation of English attributes (work in progress)

English concept names for JNHI_Drug are built from curated parts, RxNorm style, e.g.
`aripiprazole 6 MG Oral Tablet [Abilify]`. Only the parts are curated by hand; the names are generated.
The same parts (ingredient, strength, dose form, brand name, manufacturer) are the input for the
Vocabulary Team's LLM-supported pilot (OHDSI/Vocabulary-v5.0#1320).

## Pipeline

1. `scripts/xlsx2tsv.py <xlsx files>`: the MHLW files to one TSV (standard library only)
2. `scripts/parse.py <all.tsv>`: normalizes the text (NFKC) and parses each row into
   dose form (from keywords in the product name), strength amounts, unit of pricing and maker label (「」)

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
| `brands.tsv` | Brand name stem → romanized brand name | to do |

Coverage on the 2026-12-04 list (12,588 rows): dose form found for 99%, strength parsed for 99%.
The rest (kits, blood products, special units such as JAU or IR) will get per-code overrides.

The English names are translations by the contributor, not official MHLW translations.
Source data: 厚生労働省「薬価基準収載品目リスト」, used under the Public Data License 1.0 (PDL1.0).
