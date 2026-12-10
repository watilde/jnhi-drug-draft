"""Parse the MHLW drug price list into structured fields.

Usage: python3 parse.py <all.tsv> > parsed.tsv

<all.tsv> is the output of xlsx2tsv.py (15 source columns + source file).
Only the standard library is used.
"""
import csv
import os
import re
import sys
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
DICT = os.path.join(HERE, '..', 'dict')

SRC_COLS = ['category', 'drug_code', 'ingredient_name', 'strength', 'jp_flag',
            'narcotic_flag', 'asterisk_flag', 'product_name', 'manufacturer',
            'generic_flag', 'brand_flag', 'brand_with_generic_flag', 'price',
            'transitional_expiry', 'remarks', 'source_file']


def nfkc(s):
    return unicodedata.normalize('NFKC', s or '').strip()


def load_tsv(name):
    path = os.path.join(DICT, name)
    with open(path, encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t'))


DOSE_FORMS = load_tsv('dose_forms.tsv')
for _d in DOSE_FORMS:
    # 're:' keywords are regular expressions, used where a plain substring would hit brand names
    _d['regex'] = re.compile(_d['keyword'][3:]) if _d['keyword'].startswith('re:') else re.compile(re.escape(_d['keyword']))
    _d['length'] = len(re.sub(r'\(.*\)|\\.', '', _d['keyword'][3:])) if _d['keyword'].startswith('re:') else len(_d['keyword'])
DOSE_FORMS.sort(key=lambda d: -d['length'])

# Units used in the strength column, in the order they must be tried (longest first)
AMOUNT_UNITS = {
    '低分子ヘパリン国際単位': 'anti-Xa IU', '低分子量ヘパリン単位': 'anti-Xa U',
    'エルカトニン単位': 'elcatonin U', '酢酸テリパラチド単位': 'teriparatide U', 'U.S.P.単位': 'USP U',
    '万国内標準単位': '10^4 JRU', '国内標準単位': 'JRU', 'K単位': 'KU', 'KE': 'KE', 'JAU': 'JAU', 'IR': 'IR',
    '万国際単位': '10^4 IU', '国際単位': 'IU', '万単位': '10^4 U', 'モル': 'mol', '単位': 'U', 'KIU': 'KIU',
    'mg': 'mg', 'μg': 'mcg', 'g': 'g', 'mL': 'mL', 'L': 'L', 'mEq': 'mEq',
    'mmol': 'mmol', 'kBq': 'kBq', 'MBq': 'MBq', 'GBq': 'GBq', 'cm2': 'cm2',
    'cm': 'cm', 'mm': 'mm', '%': '%',
}
UNIT_RE = '|'.join(re.escape(u) for u in sorted(AMOUNT_UNITS, key=len, reverse=True))

# Unit of pricing: the thing the price is per (1錠 = per tablet)
PACK_UNITS = {
    '錠': 'tablet', 'カプセル': 'capsule', '包': 'packet', '管': 'ampoule',
    '瓶': 'vial', '筒': 'syringe', '袋': 'bag', 'キット': 'kit', '枚': 'sheet',
    '個': 'piece', '本': 'unit', '丸': 'pill', 'シート': 'sheet', '吸入': 'inhalation',
    '容器': 'container', '組': 'set', '缶': 'can', '噴霧': 'spray', 'セット': 'set', 'カセット': 'cassette', 'シリンジ': 'syringe', 'ブリスター': 'blister', '患者当たり': 'patient',
    '滴': 'drop', '回分': 'dose', '人分': 'person', '枚入': 'sheet', 'バイアル': 'vial',
}
PACK_RE = '|'.join(re.escape(u) for u in sorted(PACK_UNITS, key=len, reverse=True))


def maker_label(product):
    """Text in 「」 at the end of a generic product name, e.g. 「トーワ」."""
    m = re.search(r'「([^」]*)」', product)
    return m.group(1) if m else ''


def dose_form(category, product, strength):
    p = re.sub(r'「[^」]*」', '', product)
    for d in DOSE_FORMS:
        if d['category'] not in ('*', category):
            continue
        if d['regex'].search(p):
            return d['dose_form_en'], d['keyword']
    # Fallback on the unit of pricing
    for k, form in (('錠', 'Oral Tablet'), ('カプセル', 'Oral Capsule')):
        if re.search(r'1' + k, strength) and category == '内用薬':
            return form, '(strength:%s)' % k
    if category == '注射薬':
        return 'Injection', '(category)'
    # Bulk substances priced per weight or volume (mostly Japanese Pharmacopoeia, 原末)
    route = {'内用薬': 'Oral', '外用薬': 'Topical', '歯科用薬剤': 'Dental'}.get(category, '')
    if re.fullmatch(r'[\d.,]+g', strength):
        return (route + ' Powder').strip(), '(bulk:g)'
    if re.fullmatch(r'[\d.,]+(mL|L)', strength):
        return (route + ' Solution').strip(), '(bulk:mL)'
    if category == '外用薬' and re.fullmatch(r'[\d.]+%[\d.]+(mL|g)', strength):
        return 'Topical Solution', '(topical:%)'
    return '', ''


FORM_PATTERNS = [d['regex'] for d in DOSE_FORMS] + [re.compile(k) for k in ('配合', '点滴用', '静注用', '用')]


def brand_stem(product, ingredients, manufacturer, label):
    """Return (kind, stem). kind is 'brand' or 'generic'.

    Generic-name products carry a maker label in 「」 or are unified listings (no manufacturer);
    otherwise the product name up to the first dose-form keyword or digit is the brand stem.
    """
    p = re.sub(r'「[^」]*」', '', product)
    p = re.sub(r'\([^)]*\)', '', p)
    cut = len(p)
    for rx in FORM_PATTERNS:
        m = rx.search(p)
        if m and m.start() > 0:
            cut = min(cut, m.start())
    m = re.search(r'[\d.]', p)
    if m and m.start() > 0:
        cut = min(cut, m.start())
    stem = p[:cut].strip(' -・')
    if label or not manufacturer or not stem:
        return 'generic', ''
    if ingredients.startswith(stem) or (len(stem) >= 4 and stem[:4] == ingredients[:4]):
        return 'generic', ''
    return 'brand', stem


def parse_strength(s):
    """Split the strength text into (amounts, pack_unit, extra).

    amounts: list of (value, unit) in the order they appear, e.g. 25mg1錠 -> [(25, mg)], tablet
    """
    rest = s
    extra = ''
    m = re.search(r'\(([^)]*)\)$', rest)
    if m:
        extra = m.group(1)
        rest = rest[:m.start()]
    # (500mg)1瓶: the amount in brackets is the content of the container
    rest = re.sub(r'^\(([^)]*)\)', r'\1', rest)
    rest = rest.replace('約', '')
    # 各6,000単位入: drop 各 / 入
    rest = re.sub(r'^各', '', rest).replace('単位入', '単位')
    # moiety prefix such as 鉄50mg (as iron), カリウム4mEq, FRM20mg
    m = re.match(r'^([^\d(]+?)(?=[\d])', rest)
    if m and not re.match(r'^(' + PACK_RE + r')', rest):
        extra = ('as ' + m.group(1)) + ('; ' + extra if extra else '')
        rest = rest[m.end():]
    # counts inside the text: 60ブリスター, 30吸入, 2袋1組, 10個, 10丸
    def count(mm):
        nonlocal extra
        word = {'吸入': 'inhalations', 'ブリスター': 'blisters', '袋': 'bags', '瓶': 'vials', '管': 'ampoules',
                'キット': 'kits', '筒': 'syringes', '枚': 'sheets', '個': 'pieces', '丸': 'pills'}[mm.group(2)]
        extra = (mm.group(1).replace(',', '') + ' ' + word) + ('; ' + extra if extra else '')
        return ''
    rest = re.sub(r'(?<![\d.])([\d,]+)(吸入|ブリスター)', count, rest)
    rest = re.sub(r'(?<![\d.])([2-9]|[1-9]\d+)(袋|瓶|管|キット|筒|枚)(?=1組$)', count, rest)
    rest = re.sub(r'^([2-9]|[1-9]\d+)(個|丸)$', count, rest)
    rest = re.sub(r'1(瓶|管)(?=1組$)', '', rest)
    pack = ''
    m = re.search(r'1(' + PACK_RE + r')$', rest) or re.search(r'(' + PACK_RE + r')$', rest)
    if m:
        pack = PACK_UNITS[m.group(1)]
        rest = rest[:m.start()]
    amounts = []
    pos = 0
    for m in re.finditer(r'([\d.,]+)(' + UNIT_RE + r')', rest):
        if rest[pos:m.start()].strip(' /×'):
            return None
        amounts.append((m.group(1).replace(',', ''), AMOUNT_UNITS[m.group(2)]))
        pos = m.end()
    if rest[pos:].strip():
        # a bare pack count such as 1錠 is fine, anything else is unparsed
        return None
    return amounts, pack, extra


def main():
    rows = csv.reader(open(sys.argv[1], encoding='utf-8'), delimiter='\t')
    out = csv.writer(sys.stdout, delimiter='\t', lineterminator='\n')
    out.writerow(['drug_code', 'category', 'ingredients_ja', 'strength_ja', 'product_ja',
                  'manufacturer_ja', 'maker_label_ja', 'dose_form_en', 'dose_form_keyword',
                  'strength_parsed', 'amounts', 'pack_unit', 'strength_extra', 'kind', 'brand_stem_ja'])
    for r in rows:
        d = dict(zip(SRC_COLS, r))
        cat = d['category']
        product = nfkc(d['product_name'])
        strength = nfkc(d['strength'])
        form, kw = dose_form(cat, product, strength)
        ps = parse_strength(strength)
        if ps:
            amounts, pack, extra = ps
            amt = ' + '.join('%s %s' % a for a in amounts)
        else:
            amounts, pack, extra, amt = [], '', '', ''
        ing, mfr, label = nfkc(d['ingredient_name']), nfkc(d['manufacturer']), maker_label(product)
        kind, stem = brand_stem(product, ing, mfr, label)
        out.writerow([d['drug_code'], cat, ing, strength, product, mfr, label, form, kw,
                      'Y' if ps else 'N', amt, pack, extra, kind, stem])


if __name__ == '__main__':
    main()
