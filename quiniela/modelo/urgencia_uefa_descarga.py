import re,subprocess,json,sys,html
UA="Mozilla/5.0"
def get(u):
    return subprocess.run(['curl','-s','--compressed','-A',UA,u],capture_output=True,text=True).stdout
out=[]
for comp in ('europa-conference-league',):
  for y in range(2021,2024):
    base=f"https://www.betexplorer.com/football/europe/{comp}-{y}-{y+1}/results/"
    s=get(base)
    st=re.findall(r'href="\?stage=([^"]+)"[^>]*>(Group Stage|League phase|League Phase|Main)<',s)
    if not st: print(comp,y,'sin fase',file=sys.stderr); continue
    sid=st[0][0]; g=get(base+'?stage='+sid)
    open(f'/tmp/bx/raw/{comp}_{y}.html','w').write(g)
    rnd=None
    for m in re.finditer(r'<th class="h-text-left" colspan="2">([^<]*)</th>|<tr><td class="h-text-left"><a[^>]*><span>(.*?)</span> - <span>(.*?)</span></a></td><td class="h-text-center"><a[^>]*>([^<]*)</a></td>(.*?)<td class="h-text-right h-text-no-wrap">([^<]*)</td></tr>',g,re.S):
        if m.group(1) is not None: rnd=m.group(1); continue
        h=re.sub('<[^>]+>','',m.group(2)); a=re.sub('<[^>]+>','',m.group(3))
        odds=[float(x) for x in re.findall(r'data-odd="([0-9.]+)"',m.group(5))]
        out.append(dict(comp=comp,season=y,round=rnd,home=html.unescape(h),away=html.unescape(a),score=m.group(4),odds=odds,date=m.group(6)))
    print(comp,y,st[0][1],sum(1 for o in out if o['comp']==comp and o['season']==y),file=sys.stderr)
json.dump(out,open('/tmp/bx/partidos_uecl2.json','w'),ensure_ascii=False)
