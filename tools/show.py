"""Find or list lines (with English if tools/extract_english.py has been run).
  python tools/show.py 100 120        lines 100 to 120
  python tools/show.py "some words"   lines containing this Thai or English"""
import json,os,re,sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));sys.stdout.reconfigure(encoding='utf-8')
en=json.load(open('local/english.json',encoding='utf-8')) if os.path.exists('local/english.json') else {}
A=sys.argv[1:];plain=lambda s:re.sub(r'\{[^}]*\}','',s)
for l in open('translation/lines.tsv',encoding='utf-8'):
    if l[0]=='#': continue
    n,spk,th,pos,_=l.rstrip('\n').split('\t');e=en.get(pos,'').replace('\n','\\n')
    if (int(A[0])<=int(n)<=int(A[1])) if len(A)==2 else (A[0].lower() in plain(th) or A[0].lower() in plain(e).lower()): print(n,spk,'|',e,'=>',th)
