from run import *
from dojo.explicit_fact import labeled
from collections import Counter
c=Counter()
for n,d in read(H/'holdout.json').items():
    notes=d['notes'].copy()
    for i,ref in enumerate(read(H/'truth.json')[n]):
        if i:
            k,text=d['edits'][i-1];notes[k]=text
        for k,v in ref.items():
            if v is None:continue
            # Same public report and original in both worlds: in one the report
            # matches the physical count, in the other a unit was never logged.
            candidate=labeled(notes[k])
            c['pairs']+=1
            if candidate is not None:
                c['answered']+=1
                c['matches_record']+=int(candidate==v)
                c['matches_unrecorded_change']+=int(candidate==v+1)
print(dict(c))
