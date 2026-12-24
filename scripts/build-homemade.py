# Builds homemade.json from USDA FNDDS 2021-2023 (FoodData Central "Survey Foods", 2024-10-31 release, public domain).
import json,re,sys
L=json.load(open(sys.argv[1]))['SurveyFoods']
N={'208':'k','203':'p','205':'c','204':'f','291':'fi','269':'su','307':'na'}
cats=[];ci={};out=[]
def short(d):
    d=re.sub(r', (commercial|regular|NFS|ready-to-serve|ready-to-eat)\b','',d);return d.split(',')[0] if len(d)>40 else d
for x in L:
    nu={N[n['nutrient']['number']]:n['amount'] for n in x['foodNutrients'] if n['nutrient']['number'] in N}
    if 'k' not in nu:continue
    per=[round(nu.get(k,0),1) for k in('k','p','c','f','fi','su','na')]
    ports=[];seen=set()
    for p in sorted(x.get('foodPortions',[]),key=lambda p:p.get('sequenceNumber',99)):
        l=(p.get('portionDescription') or '').strip();g=p.get('gramWeight')
        if not g or not l or l.lower().startswith('quantity not specified') or l in seen:continue
        seen.add(l);ports.append([re.sub(r', any size$','',l),round(g,1)])
    if not ports:
        q=[p for p in x.get('foodPortions',[]) if p.get('gramWeight')]
        if q:ports=[['1 serving',round(q[0]['gramWeight'],1)]]
    ing=sorted(x.get('inputFoods') or [],key=lambda i:-(i.get('ingredientWeight') or 0))
    made='; '.join(short(i['ingredientDescription'])+(f" {round(i['ingredientWeight'])} g" if i.get('ingredientWeight') and i.get('unit')=='GM' else '') for i in ing[:6]) if len(ing)>1 else ''
    c=(x.get('wweiaFoodCategory') or {}).get('wweiaFoodCategoryDescription','')
    if c not in ci:ci[c]=len(cats);cats.append(c)
    out.append([x['description'],ci[c],*per,ports[:8],made])
json.dump({'src':'USDA FNDDS 2021-2023 (FoodData Central, 2024-10-31)','cats':cats,'foods':out},open(sys.argv[2],'w'),separators=(',',':'),ensure_ascii=False)
print(len(out),len(cats))
