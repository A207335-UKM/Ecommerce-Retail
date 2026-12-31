"""Private pilot. No raw identifiers leave clean()."""
import ast, json, re
from pathlib import Path
from io import BytesIO
import pandas as pd
import numpy as np

API = 'https://malaysia-holiday.dydxsoft.my/api/v1/holidays?year=2026'
MODEL = 'sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2'
topics = {
    'Delivery':'shipping took forever, slow delivery, parcel arrived late, expensive shipping fees',
    'Packaging':'poor packaging, wrapping needs improvement, parcel box protection',
    'Fit':'wrong size, too small, short length, shoes do not fit, limited color options',
    'Contents':'wrong item, missing parts, remote without batteries, empty bottles, inaccurate order',
    'Quality':'damaged dented broken item, poor material, bad smell, weak performance and durability',
    'Checkout':'payment failed, ShopeePay error, purchase blocked at checkout',
    'Rewards':'voucher redemption failed, coupons, promotions, reduced rewards and coins',
    'Interface':'video ads, app glitches, games, home screen layout and navigation',
    'Other':'other unclear issue, unrelated experience or general comments'
}
def require(condition, msg):
    if not condition:
        raise ValueError(msg)

def sheets(raw):
    return pd.read_excel(BytesIO(raw), sheet_name=None)

def profile(w, calendar):
    frames = {**w, 'API':pd.DataFrame(json.loads(calendar)['data'])}
    return {k:dict(rows=len(f), missing=int(f.isna().sum().sum()),
                   duplicate_rows=int(f.astype(str).duplicated().sum()),
                   duplicate_keys=int(f.iloc[:,0].duplicated().sum()) if k!='API' else None)
            for k,f in frames.items()}

def scrub(t):
    require(isinstance(t,str) and t.strip(), 'blank text')
    t = re.sub(r'https?://\S+|\S+@\S+|@\w+|\+?\d(?:[\s().-]*\d){7,}', '[removed]', t)
    require('@' not in t and not re.search(r'\d{8}', t), 'possible personal data')
    return ' '.join(t.split())

def clean(w, calendar):
    p,a,u,x = (w[k] for k in ['Products','Apps','Users','Exclusions'])
    for f,key in [(p,'sample_no'),(a,'app_row'),(u,'reviewer_ref'),(x,'sample_no'),(a,'reviewer_ref')]:
        require(f[key].is_unique and not f.isna().any().any(), 'missing or duplicate '+key)
    require(set(p.sample_no).isdisjoint(x.sample_no) and len(p)==86 and len(x)==11,'product coverage')
    require(len(a)==8 and set(a.reviewer_ref)==set(u.reviewer_ref),'alias coverage')
    require(u.reviewer_ref.str.fullmatch('APP[0-9]{3}').all() and u.display_code.str.fullmatch('Reviewer [0-9]{3}').all() and u.view_locale.isin(['ms','en','zh']).all(),'unsafe alias')
    require(((u.helpful_votes>=0)&(u.helpful_votes%1==0)).all(),'invalid votes')
    days = {}
    events=json.loads(calendar)['data']
    states=set('JHR KDH KTN KUL LBN MLK NSN PHG PJY PLS PNG PRK SBH SGR SWK TRG'.split())
    for h in events:
        date=pd.Timestamp(h['date'])
        codes=set(h['state_codes'])
        require(date.year==2026 and codes and codes<=states and h['name'],'invalid calendar')
        if codes==states:
            days.setdefault(date,set()).add(h['name'])
    require(len(days)>0 and len(events)>=len(w['Holidays']), 'incomplete calendar')
    rows=[]
    for r in p.itertuples():
        tags=[v[2] for v in ast.literal_eval(r.source_annotations)]
        parts=r.aspect_opinion_text.split('|')
        require(len(tags)==len(parts)==r.pos+r.neu+r.neg and
                [tags.count(k) for k in ['POS','NEU','NEG']]==[r.pos,r.neu,r.neg],'annotation mismatch')
        focus=' | '.join(s.strip() for s,t in zip(parts,tags) if t=='NEG')
        rows.append(('P'+str(r.sample_no),'Product',scrub(r.aspect_opinion_text),
                     scrub(focus or r.aspect_opinion_text),r.neg,None,None,None,None))
    for r in a.merge(u,on='reviewer_ref',validate='one_to_one').itertuples():
        d=pd.Timestamp(r.displayed_date)
        require(d.year==2026,'app date outside calendar')
        nearest=min(days,key=lambda k:(abs((d-k).days),k))
        gap=(d-nearest).days
        event=' / '.join(sorted(days[nearest])) if abs(gap)<=2 else None
        t=scrub(r.summary_en)
        rows.append(('A'+str(r.app_row),'App',t,t,None,d.date(),r.helpful_votes,event,gap if event else None))
    original=pd.DataFrame(rows,columns='review_id channel body focus neg review_date votes holiday offset_days'.split())
    require(p.origin.eq('Original').all(),'product provenance')
    for r in p.itertuples():
        require((r.category=='Unknown' and r.subcategory=='Unknown') or
                (r.category!='Unknown' and bool(r.evidence.strip()) and r.evidence.lower() in r.aspect_opinion_text.lower()),'category evidence')
    demo=w['DemoReviews']
    users=w['DemoUsers']
    require(len(demo)==1200 and len(users)==400 and not demo.isna().any().any() and not users.isna().any().any(),'demo coverage')
    require(users.user_id.is_unique and demo.review_id.is_unique and users.user_id.str.fullmatch('SIM-U[0-9]{3}').all()
            and demo.review_id.str.fullmatch('SIM-R[0-9]{4}').all() and set(users.user_id)==set(demo.user_id),'demo keys')
    require(demo.origin.eq('Simulated').all() and users.origin.eq('Simulated').all(),'demo provenance')
    require(users.age_band.isin(['18-24','25-34','35-44','45-54','55+']).all() and
            users.region.isin(['Penang','Selangor','Johor','Sabah','Sarawak','Kuala Lumpur','Perak','Melaka']).all(),'demo profiles')
    require(demo.category.eq('Clothing').all() and set(demo.subcategory)==set(['T-shirts','Shirts','Dresses','Jeans','Skirts','Hoodies','Jackets','Trousers'])
            and demo.item_code.str.fullmatch('SIM-[0-9]{3}').all() and demo.groupby('item_code').subcategory.nunique().max()==1,'demo categories')
    require(demo.stars.isin([1,2,3,4,5]).all() and demo['size'].isin(['XS','S','M','L','XL','XXL']).all(),'demo rating or size')
    for r in demo.itertuples():
        body=scrub(r.review_text)
        rows.append((r.review_id,'Demo',body,body,None,None,None,None,None))
    return pd.DataFrame(rows,columns=original.columns)

def context(w):
    rows=[]
    for r in w['Products'].itertuples():
        rows.append(('P'+str(r.sample_no),'Original',r.category,r.subcategory,r.evidence,None,None,None,None,None,None,None))
    for r in w['Apps'].merge(w['Users'],on='reviewer_ref',validate='one_to_one').itertuples():
        rows.append(('A'+str(r.app_row),'Original','App','Shopee MY',None,r.display_code,r.view_locale,None,None,None,None,None))
    users=w['DemoUsers'].drop(columns='origin')
    for r in w['DemoReviews'].merge(users,on='user_id',validate='many_to_one').itertuples():
        rows.append((r.review_id,'Simulated',r.category,r.subcategory,None,r.user_id,None,r.age_band,r.region,r.item_code,r.size,r.stars))
    return pd.DataFrame(rows,columns='review_id origin category subcategory evidence reviewer_code view_locale age_band region item_code garment_size stars'.split())

def enrich(df, folder):
    import onnxruntime as ort
    from tokenizers import Tokenizer
    folder=Path(folder)
    tok=Tokenizer.from_file(str(folder/'tokenizer.json'))
    tok.enable_truncation(max_length=128)
    tok.enable_padding(pad_id=1,pad_token='<pad>')
    session=ort.InferenceSession(str(folder/'model.onnx'),providers=['CPUExecutionProvider'])
    texts=list(dict.fromkeys([*topics.values(),*df.body,*df.focus]))
    vectors={}
    for i in range(0,len(texts),16):
        batch=texts[i:i+16]
        enc=tok.encode_batch(batch)
        ids=np.array([e.ids for e in enc],dtype=np.int64)
        mask=np.array([e.attention_mask for e in enc],dtype=np.int64)
        out=session.run(None,dict(input_ids=ids,attention_mask=mask,token_type_ids=np.zeros_like(ids)))[0]
        v=(out*mask[:,:,None]).sum(1)/mask.sum(1,keepdims=True)
        v/=np.linalg.norm(v,axis=1,keepdims=True)
        require(v.shape==(len(batch),384) and np.isfinite(v).all(),'invalid embedding')
        vectors.update(zip(batch,v.tolist()))
    matrix=np.array([vectors[t] for t in topics.values()])
    sims=np.array([vectors[t] for t in df.focus])@matrix.T
    return df.assign(embedding=df.body.map(vectors), focus_vector=df.focus.map(vectors),
                     topic=[list(topics)[i] for i in sims.argmax(1)], similarity=sims.max(1))
