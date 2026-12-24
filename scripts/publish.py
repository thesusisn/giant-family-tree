"""Hide living people. Run on its own, it writes work/poster.html from work/data2.json, which stays private.
Anyone within 4 generations with no recorded death is treated as living.
"""
import json

def redact(d):
    P = d['p']
    for p in P:
        if p['g'] <= 4 and not p['dy'] and not p['d']:
            p.update(n='Living relative' if p['g'] else 'You', b=[], d=[], u=[], by=None, dy=None, sib=[], a=[], f=[], fc=[], hid=1)
        else:
            p['sib'] = [s for s in p['sib'] if s[2] or (s[1] and s[1] < 1915) or (not s[1] and p['g'] > 4)]
    return d

def page(d, tpl, out):
    s = json.dumps(d, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
    n = format(len(d['p']) - 1, ',')
    open(out, 'w').write(open(tpl).read().replace('__DATA__', s).replace('__N__', n))

if __name__ == '__main__':
    page(redact(json.load(open('work/data2.json'))), 'templates/poster.html', 'work/poster.html')
