"""Published-data invariants. Run by the data workflows BEFORE they commit, so a broken file is never published.
 - positions.json: unique ids (text.json, affinity.bin and the site are keyed by id)
 - text.json: every key is an id of positions.json
 - professors.json: unique ids
 - crawler/state.json (if present): unique ids"""
import sys,os,json,collections
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');D=os.path.join(ROOT,'docs','data')
bad=0
def chk(name,cond,detail=''):
    global bad;print(('ok   ' if cond else 'FAIL ')+name+(('  '+detail) if detail and not cond else ''));bad+=0 if cond else 1
def dups(ids):return [i for i,n in collections.Counter(ids).items() if n>1]
P=json.load(open(os.path.join(D,'positions.json')))['positions'];d=dups(p['id'] for p in P)
chk('positions.json: ids are unique',not d,f'{len(d)} duplicated, e.g. {d[:5]} -> '+'; '.join(p['url'] for p in P if p['id'] in d[:2]))
chk('positions.json: ids are integers',all(isinstance(p['id'],int) for p in P))
T=json.load(open(os.path.join(D,'text.json')))['text'];ids={str(p['id']) for p in P}
orphan=[k for k in T if k not in ids];chk('text.json: every key belongs to a position',not orphan,f'{len(orphan)} orphan keys e.g. {orphan[:3]}')
pr=json.load(open(os.path.join(D,'professors.json')));pr=pr.get('professors',pr);d=dups(p['id'] for p in pr);chk('professors.json: ids are unique',not d,f'{d[:5]}')
sp=os.path.join(ROOT,'crawler','state.json')
if os.path.exists(sp):
    st=json.load(open(sp))['positions'];d=dups(r['id'] for r in st.values());chk('state.json: ids are unique',not d,f'{d[:5]}')
print('all passed' if not bad else f'{bad} FAILED');sys.exit(1 if bad else 0)
