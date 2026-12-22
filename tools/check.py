"""Checks translation/ for mistakes that would break the mod or crash the game.  Run: python tools/check.py"""
import os,re,sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));sys.stdout.reconfigure(encoding='utf-8')
PAIR={'b','i','u','s','size','cps','font','color','alpha','a','k'};SINGLE={'w','p','nw','fast'};bad=[]
def rows(name,cols):
    for i,l in enumerate(open('translation/'+name,encoding='utf-8'),1):
        l=l.rstrip('\n')
        if not l or l[0]=='#': continue
        c=l.split('\t')
        if len(c)!=cols: bad.append(f'{name}:{i}: expected {cols} columns separated by tabs, found {len(c)}');continue
        yield i,c
def tags(where,t,st):
    t=t.replace('{{','');u=re.sub(r'\{[^{}]*\}','',t)
    if '{' in u or '}' in u: bad.append(f'{where}: a {{ or }} is not closed')
    for x in re.findall(r'\{([^{}]*)\}',t):
        if x[:1]=='#': continue
        n=re.split('=',x.lstrip('/'))[0]
        if n not in PAIR|SINGLE: bad.append(f'{where}: unknown tag {{{x}}}')
        elif x[0]=='/':
            # the game itself closes tags out of order, so only "never opened" is a mistake
            if n in st: st.remove(n)
            else: bad.append(f'{where}: {{{x}}} closes a tag that is not open')
        elif n in PAIR: st.append(n)
def text(where,t):
    if not t.strip(): bad.append(f'{where}: the Thai is empty')
    if re.search(r'(?<!%)(%%)*%(?!%)',t): bad.append(f'{where}: write %% instead of %')
    if re.search(r'(?<!\[)(\[\[)*\[(?!\[)',t): bad.append(f'{where}: write [[ instead of [')
n=0;st=[];pos=set()
for i,(no,spk,th,p,fp) in rows('lines.tsv',5):
    n+=1;w=f'lines.tsv:{i} (line {no})'
    if no!=str(n): bad.append(f'{w}: line numbers must stay in order, expected {n}');n=int(no) if no.isdigit() else n
    if not re.fullmatch(r'\w+:\d+:\d+',p) or not re.fullmatch('[0-9a-f]{8}',fp): bad.append(f'{w}: the last two columns must not change')
    if p in pos: bad.append(f'{w}: script position used twice')
    pos.add(p);text(w,th)
    if spk[-1:]!='+': st=[]
    tags(w,th,st)
if n!=11951: bad.append(f'lines.tsv: expected 11951 lines, found {n}')
for i,(th,p,fp) in rows('onscreen.tsv',3): text(f'onscreen.tsv:{i}',th);tags(f'onscreen.tsv:{i}',th.replace('<th>','').replace('</th>',''),[])
for i,(en,th) in rows('menus.tsv',2):
    tags(f'menus.tsv:{i}',th.replace('{}',''),[])
    if not th.strip(): bad.append(f'menus.tsv:{i}: the Thai is empty')
for b in bad[:100]: print(b)
print(f'{n} lines checked, {len(bad)} problems');sys.exit(bool(bad))
