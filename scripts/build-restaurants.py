# Builds restaurants.json from each chain's official published nutrition data.
# Sources (downloaded into one folder first, see README "Restaurant nutrition"):
#   cfa.json   <- https://www.chick-fil-a.com/nutrition-allergens (embedded JSON, extracted)
#   cp.txt     <- pdftotext -layout of Chipotle US nutrition PDF (chipotle.com/content/dam/chipotle/menu/nutrition/...)
#   sw.txt     <- pdftotext -layout of Subway US nutrition PDF (linked from subway.com/en-us/menunutrition/nutrition)
#   nix.html   <- https://www.nutritionix.com/taco-bell/menu/premium (Taco Bell's official nutrition partner)
#   sb_all.json<- https://www.starbucks.com/apiproxy/v1/ordering/{product}/{form} for each menu item
#   jj.txt     <- pdftotext -layout of resources.jimmyjohns.com/downloadable-files/NutritionGuide.pdf
#   fg.txt     <- pdftotext -layout of Five Guys US Nutrition & Allergen Guide PDF (fiveguys.com)
#   tm.txt     <- pdftotext -layout of tacomac.com/wp-content/uploads/2026/04/Allergy-Nutrition-4.2026.pdf
#   boj.json   <- scripts/bojangles-extract.py on pdftotext -layout of Bojangles' Menu Nutrition PDF
#   mm.json    <- scripts/mellow-extract.py on Mellow Mushroom's Nutrition & Allergens PDF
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
# --- Jimmy John's (official Nutrition Guide PDF, effective 08.19.2024): cal, calfat, fat, sat, trans, chol, sodium, carb, fiber, sugar, protein
P=os.path.join(D,'jj.txt')
if os.path.exists(P):
    sec=None;SEC={'LITTLE JOHNS':('Little John','little'),'8" FRENCH':('8"','sub'),'16" FRENCH':('16"','sub'),'UNWICH':('Unwich','unwich'),'SLICED WHEAT':('on Wheat','wheat'),'GARLIC HERB WRAP':('Garlic Herb Wrap','wrap'),'FLOUR WRAP':('Flour Wrap','wrap'),'DESSERTS & SIDES':('','side'),'FOUNTAIN DRINKS - 22':('22 oz','drink'),'FOUNTAIN DRINKS – 30':('32 oz','drink'),'BOTTLED DRINKS':('','drink')}
    out_before=len(out);jseen=set()
    for line in open(P,encoding='utf-8'):
        s=line.strip()
        if s.startswith('SANDWICHES -') or s in('DESSERTS & SIDES',) or s.startswith('FOUNTAIN') or s.startswith('BOTTLED') or s.startswith('ADD-ONS') or s.startswith('FREEBIES') or s.startswith('BREAD /'):
            sec=next((v for k,v in SEC.items() if k in s),None)
            if s.startswith('ADD-ONS') or s.startswith('FREEBIES') or s.startswith('BREAD /'):sec=None
            continue
        m=re.match(r'\s*(\S.*?)\s{2,}([\d,]+)\s+([\d,]+)\s+([\d.<]+)\s+([\d.<]+)\s+([\d.<]+)\s+([\d,<]+)\s+([\d,<]+)\s+([\d.<]+)\s+([\d.<]+)\s+([\d.<]+)\s+([\d.<]+)\s*$',line)
        if not m or not sec:continue
        name,k,cf,f,sat,tr,ch,na,c,fi,su,p=m.groups();name=clean(name)
        if name.isupper():name=' '.join(w if w in('BLT','J.J.B.L.T.','J.J.','JJ') else w.capitalize() for w in name.split())
        lab,cat=sec
        if cat=='little':nm=name
        elif cat=='sub':nm=f'{name} ({lab} French)'
        elif cat in('unwich','wheat','wrap'):nm=f'{name} ({lab})'
        elif cat=='drink' and lab:nm=f'{name}, {lab}'
        else:nm=name
        if nm in jseen:continue
        jseen.add(nm)
        add("Jimmy John's",nm,{'little':'1 Little John','sub':'1 sandwich','unwich':'1 Unwich','wheat':'1 sandwich','wrap':'1 wrap','drink':lab or '1 bottle','side':'1 item'}[cat],None,None,k,p,c,f,fi,su,na,'sub' if cat in('little','sub','unwich','wheat','wrap') else cat)
    print('JJ',len(out)-out_before)
# --- Five Guys (official US Nutrition & Allergen Guide, 9-1-2026): g, cal, calfat, fat, sat, trans, chol, sodium, carb, fiber, sugar, protein
P=os.path.join(D,'fg.txt')
if os.path.exists(P):
    sec=None;fg={};b=len(out)
    for line in open(P,encoding='utf-8'):
        s=line.strip()
        if s.startswith('INGREDIENT LISTING'):break
        if re.match(r'^[A-Z][A-Z &/%0-9-]+$',s):sec=s;continue
        if s.startswith('MIX-INS'):sec='MIX-INS';continue
        m=re.match(r'\s*(\S.*?)\s{2,}([\d.]+)\s+([\d,]+)\s+([\d<]+)\s+([\d.<]+)\s+([\d.<]+)\s+([\d.<]+)\s+([\d,<]+)\s+([\d,<]+)\s+([\d.<]+)\s+([\d.<]+)\s+([\d.<]+)\s+([\d.<]+)',line)
        if not m or not sec:continue
        name,g,k,cf,f,sat,tr,ch,na,c,fi,su,p=m.groups();name=clean(name)
        base=re.sub(r'\s*\(Supplier \w\)','',name)
        key=(sec,base)
        if key in fg:continue
        mini='MINI' in sec
        nm=base if sec not in('MIX-INS','MINI MILKSHAKES') else ('Mini shake add-in: ' if mini else 'Shake add-in: ')+base
        if sec.startswith('FRIES'):nm=base+' Fries'
        fg[key]=dict(g=num(g),k=num(k),p=num(p),c=num(c),f=num(f),fi=num(fi),su=num(su),na=num(na))
        add('Five Guys',nm,f'{base.split("(")[1].rstrip(")")}' if '(' in base and 'piece' in base or 'slice' in base else '1 serving'+f' ({g} g)',num(g),None,k,p,c,f,fi,su,na,'side' if sec.startswith('FRIES') else 'ingredient')
    T=lambda *ks:{x:sum(fg[k][x] for k in ks) for x in('g','k','p','c','f','fi','su','na')}
    pat=('MEAT','Hamburger Patty');bun=('BUN','Hamburger Bun');ch=('TOPPINGS','Cheese (1 slice)');bac=('MEAT','Bacon (2 pieces)');mp=('MEAT','Mini Patty');mb=('BUN','Mini Bun')
    for nm,parts in [('Hamburger (2 patties, plain)',[pat,pat,bun]),('Cheeseburger (2 patties, plain)',[pat,pat,bun,ch,ch]),('Bacon Cheeseburger (2 patties, plain)',[pat,pat,bun,ch,ch,bac]),('Little Hamburger (1 patty, plain)',[pat,bun]),('Little Cheeseburger (1 patty, plain)',[pat,bun,ch]),('Little Bacon Cheeseburger (1 patty, plain)',[pat,bun,ch,bac])]:
        try:v=T(*parts)
        except KeyError as e:print('missing',e);continue
        add('Five Guys',nm,f'1 burger ({round(v["g"])} g)',v['g'],None,v['k'],v['p'],v['c'],v['f'],v['fi'],v['su'],v['na'],'entrees')
    print('FG',len(out)-b)
# --- Taco Mac (official Allergy & Nutrition guide PDF, 4.2026): cal, calfat, fat, sat, trans, chol, sodium, carb, fiber, sugar, protein, vitA, vitC, calcium, iron
P=os.path.join(D,'tm.txt')
if os.path.exists(P):
    b=len(out);sec=None;tseen=set()
    TC={'Bites & Shares':'apps','Quesadillas':'entrees','Chicken Tenders':'entrees','Signature Burgers':'burgers','The Southeasts Original Buffalo Wings':'wings','Salads':'salads','Sandwiches & Wraps':'sub','Hand Crafted Tacos':'entrees','Knife and Fork Items':'entrees','Side Items':'sides','Desserts':'treats','Kids Menu Items':'kids'}
    for line in open(P,encoding='utf-8'):
        h=re.match(r'^\s+(\S.*?)\s{3,}(Total Calories \(kcal\)\s+)?Calories\s',line)
        if h and 'Fiber' in line:sec=h.group(1).strip();continue
        m=re.match(r'^\s*(\S.*?)\s{2,}((?:[\d.<]+\s+){14}[\d.<]+)\s*$',line)
        if not m or not sec:continue
        raw=m.group(1).strip();v=m.group(2).split();k,cf,f,sat,tr,chol,na,c,fi,su,p=v[:11]
        pm=re.search(r'\(([^()]*)\)',raw);lab=pm.group(1) if pm else '1 serving'
        lab=lab.replace(' fluid ounces',' fl oz').replace(' fluid ounce',' fl oz')
        nm=re.sub(r'\s*\([^()]*\)','',raw);nm=re.sub(r', \d+ fl oz\b','',nm)
        CH=[(r' with Tortilla Chip Choice (.+)$',r', with \1 chips'),(r' with Bun Choice (.+)$',r', \1 bun'),(r' with Bread Choice (.+)$',r', on \1'),(r' with Dressing Choice (.+)$',r', with \1 dressing'),(r' with Wing Sauce Choice (.+)$',r', \1 sauce'),(r' with Wing Rub Choice (.+)$',r', \1 dry rub'),(r' with Burger Patty Choice (.+)$',r', \1 patty'),(r' with Protein Option (.+)$',r', with \1'),(r' with (.+?) Choice (.+)$',r', with \2')]
        for a,z in CH:
            if re.search(a,nm):nm=re.sub(a,z,nm);break
        else:nm=re.sub(r' with ',', with ',nm,count=1)
        nm=nm.replace('Gluten Free','gluten-free').replace(' Regular chips',' regular chips').replace(', Regular bun',', regular bun').replace('Wing Sauces, ','Wing sauce: ').replace('Salad Dressings, with ','Dressing: ').replace(' dressing','',1 if nm.startswith('Salad Dressings') else 0)
        if nm.startswith('Wing sauce: '):nm=re.sub(r' (sauce|dry rub)$','',nm)+f', {lab}'
        if nm in('Wing Sauces','Salad Dressings'):continue
        cat='sauces' if nm.startswith('Wing sauce') else 'dressings' if nm.startswith('Dressing:') else TC.get(sec,'')
        if nm in tseen:continue
        tseen.add(nm);add('Taco Mac',nm,lab,None,None,k,p,c,f,fi,su,na,cat)
    print('TM',len(out)-b)
# --- Bojangles (official Menu Nutrition PDF, Feb 2025, bojangles.com/menu/nutrition); rows pre-extracted by bojparse.py:
#     [name, serving, section, cal, calfat, fat, sat, trans, chol, carb, sodium, sugar, protein, fiber]
P=os.path.join(D,'boj.json')
if os.path.exists(P):
    b=len(out);bseen=set()
    SZ={'Sm':'Small','Ind.':'Individual','Picnic':'Picnic','Medium':'Medium','Regular':'Regular','Large':'Large','Small':'Small','Family':'Family'}
    BC={'BISCUITS':'breakfast','SANDWICHES':'sub','SALADS':'salads','SWEETS':'treats','KIDS’ MEAL':'kids','CHICKEN':'entrees','BOWLS':'bowl','FIXIN’S':'sides','DRINKS':'drink','LEGENDARY ICED TEA':'drink','DIPPING SAUCES':'sauces','SALAD DRESSING':'dressings'}
    for nm,sv,sec,k,cf,f,sat,tr,chol,c,na,su,p,fi in json.load(open(P,encoding='utf-8')):
        nm=re.sub(r'\s*\*$','',nm).replace('’',"'").replace('‘',"'").replace('™','').replace('®','').strip()
        cat=BC.get(sec,'');lab='1 '+('piece' if sv=='1' and cat=='entrees' else 'item') if sv=='1' else sv
        if 'Milkshake' in nm:cat='treats'
        if sec=='CHICKEN' and nm in('Breast','Leg','Thigh','Wing'):nm=f'Chicken {nm} (bone-in)'
        elif re.match(r'\d+ pc',sv) and 'pc' not in nm.lower():nm=f'{nm} ({sv})'
        if cat=='kids':nm='Kids meal: '+nm+(f' ({sv})' if 'pc' in sv and '(' not in nm else '')
        if cat=='sides' and sv in SZ:nm=f'{nm}, {SZ[sv]}';lab=SZ[sv]
        if cat=='drink' and sv in SZ:lab=SZ[sv]
        if nm in bseen:continue
        bseen.add(nm);add('Bojangles',nm,lab.replace('oz',' oz').replace('  ',' '),None,None,k,p,c,f,fi,su,na,cat)
    print('BOJ',len(out)-b)
# --- Mellow Mushroom (official Nutrition & Allergens sheet, Newnan & Grant Park, Nov 2026); rows pre-extracted by mellow-extract.py:
#     [category, item, size, {k, f, sat, chol, na, c, fi, su, p, ...}]
P=os.path.join(D,'mm.json')
if os.path.exists(P):
    b=len(out);mseen=set()
    MC={'Munchies':'apps','Wings':'wings','Stone Baked Pizza (per slice)':'pizza','Build Your Own (per slice)':'pizza','Subs & Wraps':'sub','Salads':'salads','Dressings':'dressings','Sides & Sauces':'sauces','Kids Menu':'kids','Smashburger':'burgers','Desserts':'treats','Beverages':'drink','Cocktails':'drink'}
    PZ={'S 10"':'small 10"','S 10" only':'small 10"','M 14"':'medium 14"','L 16"':'large 16"'}
    for cat,item,size,v in json.load(open(P,encoding='utf-8')):
        g=lambda k:v.get(k,0) or 0
        c=MC.get(cat,'');nm=item;lab=size or '1 serving'
        if cat.endswith('(per slice)') and size in PZ:
            topping=item.split(' - ')[0] in('Meat/Protein','Veggie','Cheese','Sauce','Crust','Extra Cheese') or item.startswith(('Meat/','Veggie -','Cheese -','Sauce -','Crust -','Base -'))
            nm=(f"{item.replace(' - ',': ',1)} ({'' if item.startswith(('Crust','Base')) else 'add to '}1 slice, {PZ[size]})" if topping else f"{item.replace(' - ',', ')} (1 slice, {PZ[size]})")
            lab=f'1 slice ({PZ[size]} pie)'
            if topping:c='ingredient'
        elif size and size not in('Order','Each','Serving','Drink','One size','Side','Portion','Plate','Kids','Add-on'):nm=f'{item} ({size.lower()})'
        nm=nm.replace(' - ',', ')
        if item.startswith('Add ') or size=='Add-on' or 'add-on' in item.lower() or 'Drizzle' in item:c='ingredient'
        if 'Sauce' in item and cat=='Smashburger':c='sauces'
        if nm in mseen:continue
        mseen.add(nm);add('Mellow Mushroom',nm,lab,None,None,g('k'),g('p'),g('c'),g('f'),g('fi'),g('su'),g('na'),c)
    print('MM',len(out)-b)
# --- Paris Banh Mi (Doraville, GA): NO published nutrition. Menu items from parisbanhmidoraville.com; values are
#     ESTIMATES from typical recipes and portions (USDA ingredient values). [name, serving, k, p, c, f, fi, su, na, cat]
PBM=[
 ["Grilled Pork Banh Mi (estimate)","1 sandwich, baguette",540,26,57,23,3,11,1150,"sub"],
 ["Beef Banh Mi (estimate)","1 sandwich, baguette",525,28,56,22,3,10,1100,"sub"],
 ["Special Combo Banh Mi, cold cuts & pate (estimate)","1 sandwich, baguette",580,22,53,31,3,7,1500,"sub"],
 ["Lemongrass Chicken Banh Mi (estimate)","1 sandwich, baguette",515,28,55,20,3,9,1050,"sub"],
 ["BBQ Pork Banh Mi (estimate)","1 sandwich, baguette",545,25,59,23,3,13,1200,"sub"],
 ["Meatball Banh Mi (estimate)","1 sandwich, baguette",565,22,62,26,4,12,1250,"sub"],
 ["Fried Egg Banh Mi (estimate)","1 sandwich, baguette",515,20,51,26,3,7,900,"sub"],
 ["Tofu Banh Mi (estimate)","1 sandwich, baguette",535,20,56,26,4,8,950,"sub"],
 ["Beef Pho (estimate)","1 regular bowl",450,30,60,10,2,6,1800,"entrees"],
 ["Chicken Pho (estimate)","1 regular bowl",420,30,58,7,2,5,1700,"entrees"],
 ["Special Pho, Pho Dac Biet: steak, brisket, tendon, tripe & meatballs (estimate)","1 regular bowl",560,40,60,17,2,6,2000,"entrees"],
 ["Meatball Pho, Pho Bo Vien (estimate)","1 regular bowl",520,30,62,16,2,6,2100,"entrees"],
 ["Steak & Meatball Pho, Pho Tai Bo Vien (estimate)","1 regular bowl",540,36,61,15,2,6,2000,"entrees"],
 ["Bun Bo Hue, spicy beef noodle soup (estimate)","1 regular bowl",550,32,62,18,3,6,2100,"entrees"],
 ["Broken Rice, grilled pork chop (estimate)","1 plate",725,38,96,20,2,14,1500,"entrees"],
 ["Broken Rice, pork chop, shredded pork & egg meatloaf (estimate)","1 plate",985,55,100,38,2,15,2000,"entrees"],
 ["Broken Rice, lemongrass chicken (estimate)","1 plate",680,38,92,17,2,12,1400,"entrees"],
 ["Banh Tam Bi, rice noodles with shredded pork & coconut cream (estimate)","1 plate",650,22,90,22,3,10,1100,"entrees"],
 ["Savory Vietnamese Omelet with bread (estimate)","1 plate",520,22,45,28,2,5,950,"entrees"],
 ["Stir-Fried Macaroni with Beef (estimate)","1 plate",650,30,75,24,3,8,1400,"entrees"],
 ["Special Bun Roll (rough estimate)","1 roll",400,15,50,15,2,8,700,"entrees"],
 ["Butter Croissant (estimate)","1 croissant",270,5,31,14,1,6,300,"treats"],
 ["Classic Milk Tea with Boba (estimate)","1 regular (about 16 oz)",350,2,70,7,0,45,90,"drink"],
 ["Milk Tea with Cheese Foam (estimate)","1 regular (about 16 oz)",320,4,40,16,0,36,200,"drink"],
 ["Matcha Milk Tea with Boba (estimate)","1 regular (about 16 oz)",380,5,74,8,1,46,100,"drink"],
 ["Coconut Milk Tea with Boba (estimate)","1 regular (about 16 oz)",420,2,72,14,1,48,90,"drink"],
 ["Thai Tea with Boba (estimate)","1 regular (about 16 oz)",400,3,78,9,0,52,110,"drink"],
 ["Paris by Night, signature boba drink (rough estimate)","1 regular (about 16 oz)",460,4,80,15,0,50,180,"drink"],
 ["Fruit Tea (estimate)","1 regular (about 24 oz)",220,0,55,0,0,48,20,"drink"],
 ["Vietnamese Iced Coffee with condensed milk (estimate)","1 cup",180,3,30,5,0,30,60,"coffee"],
 ["Add Tapioca Boba (estimate)","1 drink's worth",140,0,35,0,0,14,10,"ingredient"],
]
for nm,l,k,p,c,f,fi,su,na,cat in PBM:add('Paris Banh Mi',nm,l,None,None,k,p,c,f,fi,su,na,cat)
print('PBM',len(PBM))
json.dump(out,open(os.path.join(D,'restaurants.json'),'w'),separators=(',',':'),ensure_ascii=False)
print('total',len(out))
