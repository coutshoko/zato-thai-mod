"""Build the Thai mod from translation/ into game/, and pack dist/ZATO_Thai_Mod.zip.
  python tools/build.py                       build only
  python tools/build.py --install "<path>"    also copy it into a game folder (the one with ZATO.exe)
Needs: pip install pythainlp"""
import json,os,re,sys
from pythainlp.tokenize import word_tokenize
from pythainlp.corpus.common import thai_words
from pythainlp.util import Trie
DST=os.path.abspath(sys.argv[sys.argv.index('--install')+1]) if '--install' in sys.argv else None
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));os.chdir(ROOT);W='translation/';OUT='game'
FONT="fonts/SarabunZATO-Regular.ttf";ZW="\u200b"
J=lambda p:json.load(open(W+p,encoding='utf-8'))
TAG=re.compile(r"(\{\{|\{[^{}]*\})");TH=re.compile(r"[\u0e00-\u0e7f]");CY=re.compile(r"[\u0400-\u04ff]")
trie=Trie(set(thai_words())|{w.strip() for w in open(W+'dict.txt',encoding='utf-8') if w.strip()})
def breaks(s):
    out=[]
    for p in TAG.split(s):
        if not p or TAG.fullmatch(p) or not TH.search(p): out.append(p);continue
        k=word_tokenize(p,custom_dict=trie,engine="newmm",keep_whitespace=True);b=""
        for i,t in enumerate(k):
            b+=t;n=k[i+1] if i+1<len(k) else ""
            if t and n and TH.search(t[-1]) and TH.search(n[0]): b+=ZW
        out.append(b)
    return "".join(out)
P=J('pua_map.json');h=lambda s:{c:"%04X"%ord(c) for c in s}
TALL=set("\u0E1B\u0E1D\u0E1F\u0E2C");DESC=set("\u0E0E\u0E0F")
UP=h("\u0E31\u0E34\u0E35\u0E36\u0E37\u0E47\u0E4D");LOW=h("\u0E38\u0E39\u0E3A");TONE=h("\u0E48\u0E49\u0E4A\u0E4B\u0E4C")
def marks(s):
    out,base,up=[],None,False
    for i,c in enumerate(s):
        if "\u0E01"<=c<="\u0E2E": base,up=c,False
        elif c in UP: up=True;c=chr(P[UP[c]+".left"]) if base in TALL else c
        elif c in LOW: c=chr(P[LOW[c]+".down"]) if base in DESC else c
        elif c in TONE:
            ab=up or s[i+1:i+2]=="\u0E33";t=base in TALL
            k=("upleft" if t else "up") if ab else ("left" if t else None)
            c=chr(P[TONE[c]+"."+k]) if k else c
        elif c!="\u0E33": base,up=None,False
        out.append(c)
    return "".join(out)
def tsv(name):
    for l in open(W+name,encoding='utf-8'):
        l=l.rstrip('\n')
        if l and l[0]!='#': yield l.split('\t')
def key(p):
    f,ts,sn=p.rsplit(':',2);return ['game/'+f+'.rpy',int(ts),int(sn)]
rows=[]
for n,spk,th,pos,fp in tsv('lines.tsv'):
    rows.append(dict(n=int(n),who='extend' if spk[-1]=='+' else spk,th=th.replace('\\n','\n'),key=key(pos),fp=fp))
out=[]
# Continuation lines also name the Thai font, so a save made halfway through an
# English line does not show boxes. Not when a tag is opened in one part and
# closed in another: the extra font tag would sit between them and crash.
def balanced(t):
    st=[]
    for x in re.findall(r"\{(/?)(font|i|b|u|s|size|cps|color|alpha|k|a|outlinecolor|plain)\b[^{}]*\}",t.replace('{{','')):
        if not x[0]: st.append(x[1])
        elif not st or st.pop()!=x[1]: return False
    return True
safe=[False]*len(rows);g=[]
def flush():
    ok=all(balanced(rows[k]['th']) for k in g)
    for k in g: safe[k]=ok
for i,r in enumerate(rows):
    if r['who']!='extend': flush();g=[]
    g.append(i)
flush()
for i,r in enumerate(rows):
    th=r['th'];pre=re.match(r"^[ \n]*",th)[0]
    b=marks(breaks(th[len(pre):]))
    if not CY.search(b) and (r['who']!='extend' or safe[i] or CY.search(rows[i-1]['th'])): b="{font=%s}"%FONT+b
    out.append(r['key']+[r['fp'],pre+b])
tx=[]
for th,pos,fp in tsv('onscreen.tsv'):
    th=marks(breaks(th.replace('\\n','\n'))).replace('<th>','{font=%s}'%FONT).replace('</th>','{/font}')
    tx.append(key(pos)+[fp,json.dumps(th,ensure_ascii=False)])
os.makedirs(OUT+'/thai',exist_ok=True)
for n,d in (('lines_th',out),('texts_th',tx)): json.dump(d,open(f'{OUT}/thai/{n}.json','w',encoding='utf-8'),ensure_ascii=False)
R='''# Z.A.T.O. Thai translation mod
# To go back to English, delete this file, thai_mod.rpyc and the thai/ folder.
#
# Every line of the script gets its own Thai text, found by its position in the
# script, so two characters saying the same English words can differ in Thai.
# A line whose English no longer matches (after a game update) stays in English.

init 999 python:
    def _thai_apply():
        import json, hashlib
        def same(text, fp):
            return text is not None and hashlib.md5(text.encode("utf-8")).hexdigest()[:8] == fp
        nm = renpy.game.script.namemap
        stats = [0, 0]
        def rows(fn):
            return json.loads(renpy.file(fn).read().decode("utf-8"))
        for f, ts, sn, fp, th in rows("thai/lines_th.json"):
            node = nm.get((f, ts, sn))
            if node is not None and same(getattr(node, "what", None), fp):
                node.what = th
                stats[0] += 1
            else:
                stats[1] += 1
        for f, ts, sn, fp, th in rows("thai/texts_th.json"):
            node = nm.get((f, ts, sn))
            spec = getattr(node, "imspec", None)
            if spec and len(spec[0]) == 2 and spec[0][0] == "text" and same(spec[0][1], fp):
                node.imspec = (("text", th),) + tuple(spec[1:])
                stats[0] += 1
            else:
                stats[1] += 1
        renpy.log("Thai mod: %d lines applied, %d not matched" % tuple(stats))
        return stats

    thai_mod_stats = _thai_apply()

    # use the real bold font: faked bold pushes Thai tone marks sideways
    for _thai_it in (False, True):
        config.font_replacement_map["fonts/SarabunZATO-Regular.ttf", True, _thai_it] = ("fonts/SarabunZATO-Bold.ttf", False, _thai_it)
'''
for l in open(W+'names.tsv',encoding='utf-8'):
    if l.strip() and l[0]!='#':
        v,t=re.split(r"\s*[\t|]\s?",l.rstrip("\n"),maxsplit=1);R+=f'    {v}.name = {json.dumps("{font=%s}"%FONT+marks(t),ensure_ascii=False)}\n'
R+='''
    # Asya's portrait covers the right end of the text box (from x=935).
    # Her text starts at x=268, so wrap it before the portrait.
    a.what_args["xsize"] = 652

    # places that drop or escape font tags: the log, save page names, pop-up notices
    gui.history_allow_tags = set(gui.history_allow_tags) | {"font"}
    for _thai_st in ("page_label_text", "notify_text"):
        getattr(style, _thai_st).font = "%s"

    # menus and settings: replace entries in the engine's own string table
    def _thai_ui():
        import json
        table = renpy.game.script.translator.strings[None].translations
        table.update(json.loads(renpy.file("thai/ui_th.json").read().decode("utf-8")))
    _thai_ui()
'''%FONT
nu=0;ui={}
for l in open(W+'menus.tsv',encoding='utf-8'):
    l=l.rstrip('\n')
    if not l or l[0]=='#': continue
    en,th=l.split('\t');raw=en[0]=='!';en=en.lstrip('!') if raw else en
    nl=lambda x:x.replace('\\n','\n')
    th=marks(breaks(nl(th)))
    th=th.replace('<th>','{font=%s}'%FONT).replace('</th>','{/font}') if raw else '{font=%s}'%FONT+th
    ui[nl(en)]=th;nu+=1
json.dump(ui,open(OUT+'/thai/ui_th.json','w',encoding='utf-8'),ensure_ascii=False)
print(nu,'menu texts')
open(OUT+'/thai_mod.rpy','w',encoding='utf-8').write(R)
os.makedirs(OUT+'/fonts',exist_ok=True)
import shutil,zipfile
for f in ('SarabunZATO-Regular.ttf','SarabunZATO-Bold.ttf','OFL.txt'): shutil.copy('fonts/'+f,OUT+'/fonts')
print(len(out),'lines,',len(tx),'on-screen texts')
files=[os.path.join(d,f).replace(os.sep,'/') for d,_,fs in os.walk(OUT) for f in fs if not f.endswith('.rpyc')]
os.makedirs('dist',exist_ok=True)
with zipfile.ZipFile('dist/ZATO_Thai_Mod.zip','w',zipfile.ZIP_DEFLATED) as z:
    z.write('README.md','README.txt')
    for f in sorted(files): z.write(f,f)
if DST:
    dst=DST
    if not os.path.exists(dst+'/game/scripts.rpa'): sys.exit('not the Z.A.T.O. folder: '+dst)
    for f in files: os.makedirs(os.path.dirname(dst+'/'+f),exist_ok=True);shutil.copy(f,dst+'/'+f)
    print('installed into',dst)
