import re,html,json,sys,glob
out=[]
for j in range(1,29):
    s=open(f'/tmp/qlab/j{j}.html',encoding='utf-8',errors='ignore').read()
    for m in re.finditer(r'<li class="qlp-match" id="qlp-p(\d+)".*?(?=<li class="qlp-match"|<div class="qlp-pleno|$)',s,re.S):
        b=m.group(0); n=int(m.group(1))
        pr=re.search(r'probabilidad (\d+)/(\d+)/(\d+) y el público lo juega (\d+)/(\d+)/(\d+)',b)
        if not pr:
            bar=re.findall(r'qlp-seg-pct">(\d+)%',b)[:3]; pr=None
        fin=re.search(r'qlp-fin"[^>]*>\s*([^<]+)<',b)
        real=re.search(r'qlp-real[^"]*"[^>]*>\s*([12X])',b)
        t=re.search(r'qlp-teams">([^<]+)<',b)
        out.append({"j":j,"n":n,"partido":html.unescape(t.group(1)) if t else None,
          "p":[int(x) for x in pr.groups()[:3]] if pr else ([int(x) for x in bar] if len(bar)==3 else None),
          "pub":[int(x) for x in pr.groups()[3:]] if pr else None,
          "fin":fin.group(1).strip() if fin else None,"res":real.group(1) if real else None})
json.dump(out,open('/tmp/qlab_partidos.json','w'),ensure_ascii=False)
ok=[o for o in out if o['p'] and o['pub'] and o['res']]
print(len(out),len(ok)); import collections; print(collections.Counter(o['j'] for o in ok))
