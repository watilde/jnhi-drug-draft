"""Build English attributes and concept_manual rows from the parsed list and the dictionaries.

Usage: python3 build.py <parsed.tsv> <out_dir>

Writes:
  <out_dir>/jnhi_drug_en.tsv    one row per code with the English attributes and the generated concept_name
  <out_dir>/concept_manual.tsv  rows for the concept_manual table (vocabulary_id JNHI_Drug)
  <out_dir>/issues.tsv          codes whose name could not be built completely

concept_name, RxNorm style: "<ingredients> <strength> <dose form> [<brand or maker label>]",
e.g. "aripiprazole 6 MG Oral Tablet [Abilify]", "sitagliptin phosphate 25 MG Oral Tablet [Towa]".
"""
import csv
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DICT = os.path.join(HERE, '..', 'dict')


def load(name, key, *cols):
    path = os.path.join(DICT, name)
    if not os.path.exists(path):
        return {}
    with open(path, encoding='utf-8') as f:
        return {r[key]: r for r in csv.DictReader(f, delimiter='\t')}


ING = load('ingredients.tsv', 'ingredient_ja')
MFR = load('manufacturers.tsv', 'manufacturer_ja')
LABEL = load('maker_labels.tsv', 'label_ja')
BRAND = load('brands.tsv', 'brand_stem_ja')
OVERRIDE = load('overrides.tsv', 'drug_code')

UNIT_OUT = {'mg': 'MG', 'g': 'G', 'mcg': 'MCG', 'mL': 'ML', 'L': 'L', 'IU': 'IU', 'U': 'UNT',
            '%': '%', 'mEq': 'MEQ', 'mmol': 'MMOL', 'mol': 'MOL', 'kBq': 'KBQ', 'MBq': 'MBQ',
            'GBq': 'GBQ', 'cm': 'CM', 'cm2': 'CM2', 'mm': 'MM', 'KIU': 'KIU',
            '10^4 U': '10000 UNT', '10^4 IU': '10000 IU', 'anti-Xa IU': 'anti-Xa IU', 'anti-Xa U': 'anti-Xa UNT'}
VOLUME = {'mL', 'L'}


def fmt_amount(value, unit):
    u = UNIT_OUT.get(unit, unit)
    if u.startswith('10000 '):
        return '%s %s' % (float(value) * 10000 if '.' in value else int(value) * 10000, u[6:])
    return '%s %s' % (value, u)


def strength_en(amounts_text, pack):
    """'20 mg + 2 mL' -> '20 MG in 2 ML'; '1 % + 1 g' -> '1 %'; '1 g' (bulk, no pack) -> ''."""
    if not amounts_text:
        return ''
    amounts = [a.rsplit(' ', 1) if a.count(' ') == 1 else a.split(' ', 1) for a in amounts_text.split(' + ')]
    amounts = [(v, u) for v, u in amounts]
    # unit of pricing only (1 g, 10 mL of a bulk substance)
    if len(amounts) == 1 and amounts[0][1] in ('g', 'mL', 'L') and not pack:
        return ''
    # concentration priced per g / mL: keep the concentration only
    if amounts[0][1] == '%' and all(u in ('g', 'mL') for _, u in amounts[1:]) and not pack:
        amounts = amounts[:1]
    parts = [fmt_amount(v, u) for v, u in amounts]
    if len(parts) >= 2 and (amounts[-1][1] in VOLUME or (amounts[-1][1] == 'g' and amounts[0][1] != '%')):
        return ' '.join(parts[:-1]) + ' in ' + parts[-1]
    return ' '.join(parts)


def main():
    parsed, out_dir = sys.argv[1], sys.argv[2]
    os.makedirs(out_dir, exist_ok=True)
    rows = list(csv.DictReader(open(parsed, encoding='utf-8'), delimiter='\t'))
    attrs, manual, issues = [], [], []
    for r in rows:
        code = r['drug_code']
        ing = ING.get(r['ingredients_ja'], {}).get('ingredient_en', '')
        form = r['dose_form_en']
        strength = strength_en(r['amounts'], r['pack_unit']) if r['strength_parsed'] == 'Y' else ''
        mfr = MFR.get(r['manufacturer_ja'], {}).get('manufacturer_en', '')
        label = LABEL.get(r['maker_label_ja'], {})
        label_en = label.get('label_en', '') if label.get('is_maker') == 'Y' else ''
        brand = BRAND.get(r['brand_stem_ja'], {}) if r['kind'] == 'brand' else {}
        brand_en = brand.get('brand_en', '') if brand.get('is_brand') == 'Y' else ''
        o = OVERRIDE.get(code, {})
        ing = o.get('ingredient_en') or ing
        strength = o.get('strength_en') or strength
        form = o.get('dose_form_en') or form
        brand_en = o.get('brand_en') or brand_en
        bracket = brand_en or label_en
        name = ' '.join(x for x in (ing, strength, form) if x)
        if bracket:
            name += ' [%s]' % bracket
        name = o.get('concept_name') or name
        problems = []
        if not ing:
            problems.append('no ingredient_en')
        if not form:
            problems.append('no dose form')
        if r['strength_parsed'] != 'Y' and not o.get('strength_en'):
            problems.append('strength not parsed: ' + r['strength_ja'])
        if r['kind'] == 'brand' and r['brand_stem_ja'] and not brand:
            problems.append('brand not in dictionary: ' + r['brand_stem_ja'])
        if len(name) > 255:
            problems.append('name longer than 255')
            name = name[:255]
        attrs.append([code, r['category'], ing, strength, form, brand_en, mfr, label_en, name,
                      r['product_ja'], '; '.join(problems)])
        if problems:
            issues.append([code, r['product_ja'], '; '.join(problems)])
        if ing:
            # standard_concept / invalid_reason 'X' = keep the values from load_stage
            manual.append([name, '', 'JNHI_Drug', '', 'X', code, '', '', 'X'])
    # Disambiguate names shared by several codes with the manufacturer, RxNorm Extension style ("... by Company")
    makers = {}
    for a in attrs:
        makers.setdefault(a[8], set()).add(a[6])
    by_code = {}
    for a in attrs:
        if len(makers[a[8]]) > 1 and a[6] and not OVERRIDE.get(a[0], {}).get('concept_name'):
            a[8] = (a[8] + ' by ' + a[6])[:255]
        by_code[a[0]] = a[8]
    for m in manual:
        m[0] = by_code[m[5]]
    w = lambda name: csv.writer(open(os.path.join(out_dir, name), 'w', encoding='utf-8'),
                                delimiter='\t', lineterminator='\n')
    a = w('jnhi_drug_en.tsv')
    a.writerow(['drug_code', 'category', 'ingredient_en', 'strength_en', 'dose_form_en', 'brand_en',
                'manufacturer_en', 'maker_label_en', 'concept_name', 'product_ja', 'issues'])
    a.writerows(attrs)
    m = w('concept_manual.tsv')
    m.writerow(['concept_name', 'domain_id', 'vocabulary_id', 'concept_class_id', 'standard_concept',
                'concept_code', 'valid_start_date', 'valid_end_date', 'invalid_reason'])
    m.writerows(manual)
    i = w('issues.tsv')
    i.writerow(['drug_code', 'product_ja', 'issues'])
    i.writerows(issues)
    print('codes %d, concept_manual rows %d, codes with issues %d' % (len(rows), len(manual), len(issues)),
          file=sys.stderr)


if __name__ == '__main__':
    main()
