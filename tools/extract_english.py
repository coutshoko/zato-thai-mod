"""Reads the English lines from YOUR copy of the game into local/english.json, so show.py can print them.
  python tools/extract_english.py "<game folder, the one with ZATO.exe>"
local/ is ignored by git. The game's script belongs to its author: do not commit it."""
import io,json,os,pickle,struct,sys,zlib
GAME=os.path.abspath(sys.argv[1]);os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
class Node:
    def __init__(self,*a,**k): pass
    def __setstate__(self,st):
        for d in (st if isinstance(st,tuple) else (st,)):
            if isinstance(d,dict): self.__dict__.update(d)
class Expr(str):
    def __new__(cls,s="",*a): return str.__new__(cls,s)
    def __setstate__(self,st): pass
cache={}
class Safe(pickle.Unpickler):
    def find_class(self,m,n):
        if m.startswith('renpy'):
            if n=='PyExpr': return Expr
            if n.startswith('Revertable'): return {'RevertableList':list,'RevertableSet':set}.get(n,dict)
            return cache.setdefault((m,n),type(n,(Node,),{}))
        if m in('builtins','__builtin__') and n in('set','frozenset','tuple','list','dict','str','bytes','object'):
            import builtins;return getattr(builtins,n)
        if m=='collections' and n=='OrderedDict':
            import collections;return collections.OrderedDict
        if m in('copy_reg','copyreg') and n=='_reconstructor':
            import copyreg;return copyreg._reconstructor
        raise pickle.UnpicklingError('blocked %s.%s'%(m,n))
def walk(o,seen):
    if isinstance(o,(list,tuple)):
        for x in o: walk(x,seen)
    elif isinstance(o,Node) and id(o) not in seen:
        seen[id(o)]=o
        for k,v in o.__dict__.items():
            if k!='next' and isinstance(v,(list,tuple,Node)): walk(v,seen)
f=open(GAME+'/game/scripts.rpa','rb');h=f.readline().split();K=int(h[2],16);f.seek(int(h[1],16))
idx=Safe(io.BytesIO(zlib.decompress(f.read())),encoding='latin1').load();out={}
for name,v in idx.items():
    f.seek(v[0][0]^K);d=f.read(v[0][1]^K);p=10
    while True:
        s,a,n=struct.unpack('<III',d[p:p+12]);p+=12
        if s in(0,1): break
    if not s: continue
    seen={};walk(Safe(io.BytesIO(zlib.decompress(d[a:a+n]))).load()[1],seen)
    for x in seen.values():
        if type(x).__name__=='Say': out['%s:%d:%d'%(x.name[0][5:-4],x.name[1],x.name[2])]=x.what
os.makedirs('local',exist_ok=True)
json.dump(out,open('local/english.json','w',encoding='utf-8'),ensure_ascii=False);print(len(out),'English lines')
