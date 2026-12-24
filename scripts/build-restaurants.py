# Builds restaurants.json from each chain's official published nutrition data.
# Sources (downloaded into one folder first, see README "Restaurant nutrition"):
#   cfa.json   <- https://www.chick-fil-a.com/nutrition-allergens (embedded JSON, extracted)
#   cp.txt     <- pdftotext -layout of Chipotle US nutrition PDF (chipotle.com/content/dam/chipotle/menu/nutrition/...)
#   sw.txt     <- pdftotext -layout of Subway US nutrition PDF (linked from subway.com/en-us/menunutrition/nutrition)
#   nix.html   <- https://www.nutritionix.com/taco-bell/menu/premium (Taco Bell's official nutrition partner)
#   sb_all.json<- https://www.starbucks.com/apiproxy/v1/ordering/{product}/{form} for each menu item
# Usage: python3 scripts/build-restaurants.py <folder>
import re,json,html,sys,os
D=sys.argv[1];out=[]
def clean(t):return re.sub(r'\s+',' ',html.unescape(t).replace('®','').replace('™','').replace('*','')).strip()
def num(x):
    x=str(x).replace(',','').replace('<','').strip()
    try:return float(x)
    except:return 0
def add(ch,name,l,g,ml,k,p,c,f,fi=0,su=0,na=0,cat=''):
    out.append([ch,clean(name),l,g,ml,round(num(k)),round(num(p),1),round(num(c),1),round(num(f),1),round(num(fi),1),round(num(su),1),round(num(na)),cat])
# --- Chick-fil-A
cfa=json.load(open(os.path.join(D,'cfa.json')))
REN={'Chick-fil-A Nuggets':'8 ct Chick-fil-A Nuggets','Grilled Nuggets':'8 ct Grilled Nuggets','Chick-fil-A Chick-n-Strips':'2 ct Chick-fil-A Chick-n-Strips','Chick-fil-A Waffle Potato Fries':'Small Chick-fil-A Waffle Potato Fries','Mac & Cheese':'Small Mac & Cheese','Fruit Cup':'Small Fruit Cup','Chick-fil-A Lemonade':'Small Chick-fil-A Lemonade','Chick-fil-A Diet Lemonade':'Small Chick-fil-A Diet Lemonade','Coca-Cola':'Small Coca-Cola','Dr Pepper':'Small Dr Pepper','Freshly-Brewed Sweetened Iced Tea':'Small Sweet Iced Tea','Freshly-Brewed Unsweetened Iced Tea':'Small Unsweet Iced Tea','Chick-fil-A Chick-n-Minis':'4 ct Chick-fil-A Chick-n-Minis','Hash Browns':'Small Hash Browns'}
for n,v in cfa.items():
    if re.search(r'Gallon|Bag of Ice|30 ct|10 ct|6 pack|Kid|Seasonal|Beverages$',n) or v['cat'] in('catering-entrees',):
        if not n.startswith('12 ct Grilled'):continue
    g=num((v['l'] or '').replace('g',''))or None
    add('Chick-fil-A',REN.get(n,n),'1 item'+(f' ({int(g)} g)' if g else ''),g,None,v['k'],v['p'],v['c'],v['f'],v['fi'],v['su'],v['na'],v['cat'])
# --- Chipotle (Dec 2021 US chart): serving, cal, calfat, fat, sat, trans, chol, sodium, carb, fiber, sugar, protein
t=open(os.path.join(D,'cp.txt'),encoding='utf-8').read().split('Dietary Fiber')[1].split('kids Menu')[0];cps=set()
for line in t.splitlines():
    m=re.match(r'\s+(\S.*?)\s{2,}(1 ea|\d+ oz|\d+ fl oz)\s+(.*)$',line)
    if not m:continue
    name,serv,rest=m.groups();vals=re.split(r'\s+',rest.strip())
    if len(vals)<11 or 'fl oz' in serv and int(serv.split()[0])>4:continue
    k,_,f,_,_,_,na,c,fi,su,p=vals[:11]
    if name in cps:continue
    cps.add(name)
    oz=num(serv.split()[0]) if 'oz' in serv else 0
    add('Chipotle',name,serv if serv!='1 ea' else '1 tortilla',round(oz*28.35) if oz and 'fl' not in serv else None,round(oz*29.57) if 'fl' in serv else None,k,p,c,f,fi,su,na,'ingredient')
# --- Subway (Oct 2026 US PDF): g, cal, fat, sat, trans, chol, sodium, carb, fiber, sugar, added, protein
sec=None;L=open(os.path.join(D,'sw.txt'),encoding='utf-8').read().splitlines()
for i,line in enumerate(L):
    s=line.strip()
    for key,lab in [('6" Sandwiches','6'),('Fresh Fit','fresh'),("Kids' Mini",'kids'),('WRAPS','wrap'),('Protein Pockets','pocket'),('SALADS','salad'),('PROTEIN BOWLS','bowl'),('Egg Patty on 6" Artisan Italian','bk6'),('Egg Patty on 6" Artisan Flatbread','bkflat'),('Egg Patty on 12" Wrap','bkwrap'),('8" Pizza','pizza'),('Sliders','slider'),('BREADS & INGREDIENTS','ingr'),('Cookies & Sides','side'),('Soup','soup')]:
        if s.startswith(key):sec=lab
    m=re.match(r'\s*(\S.*?)\s{2,}(\d+)\s+(\d[\d,]*)\s+([\d.<]+)\s+([\d.<]+)\s+([\d.<]+)\s+([\d.<]+)\s+([\d,<]+)\s+([\d.<]+)\s+([\d.<]+)\s+([\d.<]+)\s+([\d.<]+)\s+([\d.<]+)',line)
    if not m or sec in(None,'ingr','kids','bkflat'):continue
    name,g,k,f,sat,tr,ch,na,c,fi,su,ad,p=m.groups();name=clean(name)
    if sec=='6':
        nm=name if name.startswith('6"') else '6" '+name;add('Subway',nm,'1 sub (6")',num(g),None,k,p,c,f,fi,su,na,'sub')
        add('Subway',nm.replace('6"','Footlong'),'1 footlong',2*num(g),None,2*num(k),2*num(p),2*num(c),2*num(f),2*num(fi),2*num(su),2*num(na),'sub')
    elif sec=='fresh':add('Subway',name+' (Fresh Fit)','1 sub (6")',num(g),None,k,p,c,f,fi,su,na,'sub')
    elif sec=='wrap':add('Subway',name+' Wrap','1 wrap',num(g),None,k,p,c,f,fi,su,na,'wrap')
    elif sec=='pocket':add('Subway',name+' Protein Pocket','1 pocket',num(g),None,k,p,c,f,fi,su,na,'wrap')
    elif sec=='salad':add('Subway',name+' Salad','1 salad, no dressing',num(g),None,k,p,c,f,fi,su,na,'salad')
    elif sec=='bowl':add('Subway',name+' Protein Bowl','1 bowl',num(g),None,k,p,c,f,fi,su,na,'bowl')
    elif sec=='bk6':add('Subway',name+' (breakfast)','1 sub (6")',num(g),None,k,p,c,f,fi,su,na,'breakfast')
    elif sec=='bkwrap':add('Subway',name+' Breakfast Wrap','1 wrap',num(g),None,k,p,c,f,fi,su,na,'breakfast')
    elif sec=='pizza':add('Subway',name+' Pizza (8")','1 pizza',num(g),None,k,p,c,f,fi,su,na,'pizza')
    elif sec in('slider','side','soup'):add('Subway',name+(' Soup' if sec=='soup' and 'soup' not in name.lower() else ''),'8 oz bowl' if sec=='soup' else '1 item',num(g),None,k,p,c,f,fi,su,na,sec)
# --- Taco Bell (official nutrition via Nutritionix): cal, fat, sat, trans, chol, sodium, carb, fiber, sugar, added, protein
s=open(os.path.join(D,'nix.html'),encoding='utf-8',errors='ignore').read();seen=set()
for m in re.finditer(r'class="nmItem" title="([^"]*)".*?</td>((?:<td class="col"[^>]*>[^<]*</td>){11})',s):
    name=clean(m.group(1));v=re.findall(r'>([^<]*)</td>',m.group(2))
    if name in seen:continue
    seen.add(name);k,f,sat,tr,ch,na,c,fi,su,ad,p=v
    add('Taco Bell',name,'1 item',None,None,k,p,c,f,fi,su,na,'')
# --- Starbucks (official ordering API)
P=os.path.join(D,'sb_all.json')
if os.path.exists(P):
    sb=json.load(open(P));seen=set()
    for key,pr in sb.items():
        name=clean(pr['name']);form=key.split('/')[1]
        for sz in pr.get('sizes',[]):
            nu=sz.get('nutrition') or {};
            if not nu.get('calories'):continue
            code=sz.get('sizeCode') or '';
            if code in('Short','Trenta','Kids','Traveler') or 'Packaged' in code:continue
            facts={}
            def walk(a):
                for x in a or []:
                    facts[x.get('id')]=x.get('value');walk(x.get('subfacts'))
            walk(nu.get('additionalFacts'))
            sv=(nu.get('servingSize') or {}).get('displayValue','').strip()
            drink=bool(re.search(r'fl oz',sv))
            ml=round(num(sv.split()[0])*29.5735) if drink and sv else None
            g=num(sv.split()[0]) if sv.endswith(' g') or re.match(r'^[\d.]+ ?g$',sv) else None
            label=(f'{code} ({sv})' if code and code not in('Single','1') else sv) or '1 item'
            nm=name if not drink or form!='Iced' or name.lower().startswith('iced') or 'cold' in name.lower() or 'frappuccino' in name.lower() or 'refresher' in name.lower() else name
            nm2=(f'{nm}, {code}' if drink and code else nm)
            if nm2 in seen:continue
            seen.add(nm2)
            add('Starbucks',nm2,label,g,ml,nu['calories'].get('displayValue'),facts.get('protein'),facts.get('totalCarbs'),facts.get('totalFat'),facts.get('dietaryFiber'),facts.get('sugars'),facts.get('sodium'),'drink' if drink else 'food')
json.dump(out,open(os.path.join(D,'restaurants.json'),'w'),separators=(',',':'),ensure_ascii=False)
from collections import Counter;print(len(out),Counter(x[0] for x in out))
