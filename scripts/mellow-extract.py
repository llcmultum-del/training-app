import pdfplumber,sys,json,collections
C=[('k',600),('cf',655),('f',702),('sat',766),('tr',812),('poly',876),('mono',931),('chol',986),('na',1041),('pot',1097),('c',1152),('fi',1200),('su',1255),('add',1310),('p',1365)]
out=[];cats=collections.Counter();cat_x=None
with pdfplumber.open(sys.argv[1]) as pdf:
    for pg in pdf.pages:
        ws=pg.extract_words(keep_blank_chars=True,x_tolerance=1.5)
        lines=collections.defaultdict(list)
        for w in ws:lines[round(w['top']/4)].append(w)
        for k in sorted(lines):
            L=sorted(lines[k],key=lambda w:w['x0'])
            left=[w for w in L if w['x0']<470];size=[w for w in L if 470<=w['x0']<575];nums=[w for w in L if w['x0']>=575 and w['x1']<1395]
            if not left or not nums:continue
            v={}
            for w in nums:
                t=w['text'].strip().replace(',','')
                try:x=float(t.lstrip('<'))
                except:continue
                cx=(w['x0']+w['x1'])/2;n,c0=min(C,key=lambda c:abs(c[1]-cx))
                if abs(c0-cx)<28:v[n]=x
            if 'k' not in v:continue
            # category = words starting at the far left column; item = rest
            catw=[w for w in left if w['x0']<225]
            items=[w for w in left if w['x0']>=225]
            cat=' '.join(w['text'] for w in catw).strip();item=' '.join(w['text'] for w in items).strip()
            if not item:item,cat=cat,''
            out.append([cat,item,' '.join(w['text'] for w in size).strip(),v]);cats[cat]+=1
json.dump(out,open(sys.argv[2],'w'),ensure_ascii=False)
print(len(out),cats,file=sys.stderr)
