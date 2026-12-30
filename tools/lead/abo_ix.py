import json,gzip,glob,csv,collections,pickle,sys
D="/tmp/claude-0/s/544605272764/scratchpad/dl/"; m={r['3dmodel_id']:r for r in csv.DictReader(gzip.open(D+'probe/abo3d.csv.gz','rt'))}; out={}
def en(v):
    if not v: return ''
    for t in ('en_US','en_GB','en_CA','en_AU','en_IN','en_AE','en_SG'):
        for q in v:
            if q.get('language_tag')==t: return q.get('value','')
    return ''
for f in sorted(glob.glob(D+'abo/l_*.json.gz')):
    for l in gzip.open(f,'rt'):
        d=json.loads(l); k=d.get('3dmodel_id')
        if not k or k not in m: continue
        n=en(d.get('item_name')) or (d.get('item_name') or [{}])[0].get('value',''); t=(d.get('product_type') or [{}])[0].get('value'); o=out.get(k)
        if o and o['en']: continue
        out[k]=dict(id=k,name=n,en=bool(en(d.get('item_name'))),type=t,brand=en(d.get('brand')),color=en(d.get('color')),mat=en(d.get('material')),style=en(d.get('style')),path=m[k]['path'],faces=int(m[k]['faces']),ext=[round(float(m[k]['extent_'+c]),3) for c in 'xyz'],mats=int(m[k]['materials']),tex=int(m[k]['image_width_max'] or 0),dom=d.get('domain_name'))
pickle.dump(out,open(D+'abo/ix.pkl','wb')); c=collections.Counter(v['type'] for v in out.values()); print(len(out),len(m)); print(c.most_common(140))
im={r['image_id']:r['path'] for r in csv.DictReader(gzip.open(D+'abo/images.csv.gz','rt'))}
for f in sorted(glob.glob(D+'abo/l_*.json.gz')):
    for l in gzip.open(f,'rt'):
        d=json.loads(l); k=d.get('3dmodel_id')
        if k in out and d.get('main_image_id') in im and 'img' not in out[k]: out[k]['img']=im[d['main_image_id']]
pickle.dump(out,open(D+'abo/ix.pkl','wb')); print('img',sum('img' in v for v in out.values()))
