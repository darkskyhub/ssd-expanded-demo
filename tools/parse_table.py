import re,json
L=open('/workspace/ssd-boards/pitch_text.txt',encoding='utf-8').read().split('\n')
leg=None; rows=[]
LEGS={'EAST':'east','SOUTH':'south','NORTH':'north','WEST':'west','FAR WEST':'farwest','TAMWORTH AND THE NEW ENGLAND':'newengland','THE HUNTER':'hunter'}
pend=None
for ln in L:
    m=re.match(r'\s*(EAST|SOUTH|NORTH|WEST|FAR WEST|TAMWORTH AND THE NEW ENGLAND|THE HUNTER):',ln)
    if m: leg=LEGS[m.group(1)]; continue
    m=re.match(r'^\s*(.+?)\s+(\d+)\s+([\d.]+)\s+(.+?)\s{2,}(EXISTING|NEW)\s+(Total \d+m\d+s|Partial|Path edge)\s*$',ln)
    if m and leg:
        rows.append(dict(name=m.group(1).strip(),km=int(m.group(2)),au=float(m.group(3)),shows=m.group(4).strip(),status=m.group(5),eclipse=m.group(6),leg=leg))
sso=re.search(r'Siding Spring Observatory\s+0\s+0\s+THE SUN.*?Total (\d+m\d+s)',open('/workspace/ssd-boards/pitch_text.txt').read())
print(len(rows),sso.group(1))
for r in rows: print(r['leg'],'|',r['name'],r['km'],r['au'],'|',r['shows'],'|',r['status'],r['eclipse'])
json.dump(rows,open('table_rows.json','w'),indent=1)
