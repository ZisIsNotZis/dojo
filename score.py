from run import *
from collections import Counter
from dojo.explicit_fact import explicit,number,NUM,labeled
def decode(row,keys,audit):
    try:out=strict(row['raw'])
    except ValueError:return {}
    if type(out)!=dict or set(out)!=set(keys):return {}
    valid={}
    for k,x in out.items():
        if type(x)!=list or len(x)!=2 or not (x[0] is None or type(x[0])==int):continue
        v,q=x
        if audit:
            if type(q)!=str or not q.strip() or q not in keys[k]:continue
            if v is not None and v not in [number(s) for s in NUM.findall(q)]:continue
        elif q!=[]:continue
        valid[k]=v
    return valid
for t in [1,2]:
    rows=collect(t)
    totals=Counter()
    for name,d in read(H/'holdout.json').items():
        notes=d['notes'].copy()
        for i,truth in enumerate(read(H/'truth.json')[name]):
            if i:
                k,text=d['edits'][i-1];notes[k]=text
            assert notes.keys()==truth.keys()
            raw,audit=[decode(rows[name,i,m][1],notes,m=='audit') for m in ('direct','audit')]
            for m in ('direct','audit'):totals[m+'_tokens']+=rows[name,i,m][1]['usage']['total_tokens']
            for k,v in truth.items():
                r=raw.get(k,'invalid')
                a=audit.get(k,r)
                quote=labeled(notes[k]);totals["single"]+=int(explicit(notes[k]) is not None);totals["labeled"]+=int(quote is not None)
                totals['items']+=1
                totals['invalid']+=int(r=='invalid')
                totals['unverified']+=int(k not in audit)
                totals['raw']+=int(r==v)
                for m,x in [('numeric',r if quote is None else quote),('reader',a),('both',a if quote is None else quote)]:
                    totals[m]+=int(x==v)
                    totals[m+'_harm']+=int(r==v and x!=v)
                    totals[m+'_help']+=int(r!=v and x==v)
                if type(r)==int:
                    totals['shifted']+=1
                    totals['shifted_ok']+=int(r+1==v)
                    totals['shifted_verified']+=int((r+1 if quote is None else quote)==v)
                if r!=v or a!=v or (quote is not None and quote!=v):print(t,name,i,k,v,r,a,quote)
    print(t,'total',dict(totals))
