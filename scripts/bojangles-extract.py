import re,sys,json
num=r'\.?\d+(?:\.\d+)?'
pat=re.compile(r'(?<!\S)([A-Za-z0-9’\'&®™*\-.,/()](?:[^ ]| (?! ))*?)\s{2,}(\S+(?: (?:pc|oz|Bowl))?)\s+((?:'+num+r'\s+){10}'+num+r')(?!\S)')
rows=[];heads=[]
lines=open(sys.argv[1],encoding='utf-8').read().split('\n')
for li,line in enumerate(lines):
    for h in re.finditer(r'(?<!\S)(BISCUITS|SANDWICHES|SALADS|SWEETS|KIDS’ MEAL|CHICKEN|FIXIN’S|DRINKS|BOWLS|DIPPING SAUCES|SALAD DRESSING|LEGENDARY ICED TEA|BO BITES|CHICKEN SUPREMES|BREAKFAST|SIDES)(?!\S)',line):heads.append((li,h.start(),h.group(1)))
    for m in pat.finditer(line):
        nm=m.group(1).strip();sv=m.group(2)
        if nm in('x','X') or not re.search('[a-z]',nm):continue
        rows.append((li,m.start(),nm,sv,m.group(3).split()))
# column bands: by start x
def sec(li,x):
    c=[h for h in heads if h[0]<=li and abs(h[1]-x)<120]
    return c[-1][2] if c else ''
out=[]
for li,x,nm,sv,v in rows:
    out.append([nm,sv,sec(li,x)]+v)
json.dump(out,open(sys.argv[2],'w'),ensure_ascii=False)
for r in out:print(r[:3],r[3],r[9])
print(len(out),sorted(set(h[2] for h in heads)))
