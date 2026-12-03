"""Record ids must be unique and stable (crawler/ids.py)."""
import sys,os
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');sys.path.insert(0,os.path.join(ROOT,'crawler'))
import ids as I
from crawl import norm_url
ok=lambda n,c:(print(('ok   ' if c else 'FAIL ')+n),c or sys.exit(1))
A=norm_url('https://www.iccv.ro/organizare-admitere-la-doctorat-anul-universitar-2021-2022/');B=norm_url('https://www.mangalayatan.in/phd-admission/agriculture-course/')
ok('the two real URLs that collided in production do collide',I.base_id(A)==I.base_id(B)==67061317)
rec=lambda k,fs:{'id':I.base_id(k),'first_seen':fs,'url':k}
pos={A:rec(A,'2026-11-27'),B:rec(B,'2026-11-29')}
idx=I.IdIndex(pos)
ok('repair: exactly one record renumbered',len(idx.changes)==1 and len({r['id'] for r in pos.values()})==2)
ok('the OLDER record keeps its id',pos[A]['id']==67061317 and pos[B]['id']!=67061317)
snap={k:r['id'] for k,r in pos.items()};I.IdIndex(pos)
ok('repair is idempotent and stable',{k:r['id'] for k,r in pos.items()}==snap)
pos2={B:rec(B,'2026-11-29'),A:rec(A,'2026-11-27')};I.IdIndex(pos2)
ok('result does not depend on dict order',{k:r['id'] for k,r in pos2.items()}==snap)
ok('new id is 31-bit and deterministic',0<pos[B]['id']<=I.MASK and pos[B]['id']==I.salted_id(B,1))
# new record arriving later with an id that is already owned
pos3={A:rec(A,'2026-11-27')};ix=I.IdIndex(pos3);r=rec(B,'2026-12-03');ix.assign(B,r);pos3[B]=r
ok('assign(): a colliding NEW record gets a free id, the owner is untouched',pos3[A]['id']==67061317 and r['id']!=67061317 and ix.owner[r['id']]==B)
ok('assign(): non-colliding record keeps crc id',(lambda k:(ix.assign(k,(x:=rec(k,'2026-12-03'))),x['id']==I.base_id(k))[1])('https://example.org/x'))
# 3-way: salted id may itself collide
k1,k2,k3='u1','u2','u3';forced={k:{'id':5,'first_seen':'2026-01-0'+str(n),'url':k} for n,k in enumerate((k1,k2,k3),1)}
I.IdIndex(forced);ok('three-way collision: all unique',len({r['id'] for r in forced.values()})==3 and forced[k1]['id']==5)
print('all passed')
