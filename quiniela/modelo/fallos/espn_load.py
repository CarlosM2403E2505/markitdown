import json,glob,gzip
def load(f):
    b=open(f,'rb').read()
    if b[:2]==b'\x1f\x8b': b=gzip.decompress(b)
    return json.loads(b)
def eventos():
    out={}
    for f in sorted(glob.glob('/tmp/w/espn/*.json')):
        lg=f.split('/')[-1].split('_')[0]
        for e in load(f).get('events',[]):
            if e['status']['type'].get('completed'): out[e['id']]=(lg,e)
    return list(out.values())
if __name__=='__main__':
    ev=eventos(); print(len(ev), sum(1 for _,e in ev if e['competitions'][0].get('details')))
    import collections; print(collections.Counter(lg+e['date'][:4] for lg,e in ev))
