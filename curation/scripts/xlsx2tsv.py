import sys, zipfile, re, csv
import xml.etree.ElementTree as ET
NS={'m':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
def col(ref):
    n=0
    for ch in re.match(r'[A-Z]+',ref).group():
        n=n*26+ord(ch)-64
    return n-1
def read(path):
    z=zipfile.ZipFile(path)
    ss=[]
    if 'xl/sharedStrings.xml' in z.namelist():
        for si in ET.fromstring(z.read('xl/sharedStrings.xml')).findall('m:si',NS):
            ss.append(''.join(t.text or '' for t in si.iter('{%s}t'%NS['m'])))
    sheet=sorted(n for n in z.namelist() if n.startswith('xl/worksheets/sheet'))[0]
    rows=[]
    for r in ET.fromstring(z.read(sheet)).iter('{%s}row'%NS['m']):
        vals=['']*15
        for c in r.findall('m:c',NS):
            i=col(c.get('r'))
            if i>=15: continue
            v=c.find('m:v',NS); t=c.get('t')
            if t=='s' and v is not None: vals[i]=ss[int(v.text)]
            elif t=='inlineStr':
                vals[i]=''.join(x.text or '' for x in c.iter('{%s}t'%NS['m']))
            elif v is not None: vals[i]=v.text
        rows.append(vals)
    return rows
out=csv.writer(sys.stdout,delimiter='\t',lineterminator='\n')
for p in sys.argv[1:]:
    rows=read(p)
    for r in rows[1:]:
        if r[1].strip():
            out.writerow([x.strip() for x in r]+[p.rsplit('/',1)[-1]])
