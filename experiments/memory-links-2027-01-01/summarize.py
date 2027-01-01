from pathlib import Path
import csv, statistics as st, json, collections,sys
from itertools import product
def load(pat):
  rows=[]
  for file in sorted(Path('run01').glob('*_'+pat+'.csv')):
    for r in csv.DictReader(open(file)):
      rows.append({k:v if k in ('method','phase','topology') else float(v) for k,v in r.items()})
  return rows
B=load('batches')
C=load('costs')
seeds=[101,202,303,404,505]
topos=['sparse','hub']
methods=['forward','both','jump','reuse']
def s(rs,k):return sum(a[k] for a in rs)
def filt(rows,**kwargs):return [r for r in rows if all(r[k]==v for k,v in kwargs.items())]
def metrics(rows):return [s(rows,k) for k in ('n','answered','errors')]
def show():
 print('counts',len(B),len(C))
 for m in methods:
  b=filt(B,method=m);c=filt(C,method=m)
  print(m,metrics(b),metrics(filt(b,phase='first')),metrics(filt(b,phase='old')),s(c,'changed'),max(x['peak_process_mib'] for x in c))
  for t in topos:
   r=filt(b,topology=t,phase='first')
   print(t,'edges by depth',*(round((s(filt(r,depth=d),'raw')+s(filt(r,depth=d),'derived'))/s(filt(r,depth=d),'n'),2) for d in [4,6,8]))
   print('usec',*[round(s(filt(b,topology=t,phase=p),'query_ms')*1000/s(filt(b,topology=t,phase=p),'n'),3) for p in ('first','repeat8','retracted','restored')])
   tot=[]
   for seed in seeds:
    bc=filt(b,topology=t,seed=seed); cc=filt(c,topology=t,seed=seed)
    setup=s(cc,'ingest_ms')+cc[0]['rule_ms']
    data=s(bc,'query_ms')
    maintenance=s(cc,'delete_ms')+s(cc,'restore_ms')+s(cc,'audit_ms')
    tot.append([setup,data,maintenance,setup+data+maintenance])
   print('ms',[round(st.mean(z),2) for z in zip(*tot)])
if __name__=='__main__':show()
