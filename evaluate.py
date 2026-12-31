import csv, pathlib, sys
from collections import Counter
root=pathlib.Path(__file__).resolve().parent/'evaluation'
def read(name):
    with (root/name).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
def score():
    rows=read('labels.csv')
    pred={r['review_id']:r['topic'] for r in read('predictions.csv')}
    if len(rows)!=40 or len(pred)!=40 or {r['review_id'] for r in rows}!=set(pred):
        raise ValueError('Expected the original 40 unique IDs')
    allowed='Delivery Packaging Fit Contents Quality Checkout Rewards Interface Other'.split()
    for r in rows:
        label=r['human_topic'].strip()
        if label not in allowed: raise ValueError('Check '+r['review_id']+' label. Choose '+', '.join(allowed))
        r['predicted']=pred[r['review_id']]
        r['match']=int(label==r['predicted'])
    with (root/'scored.csv').open('w',encoding='utf-8-sig',newline='') as f:
        out=csv.DictWriter(f,fieldnames=list(rows[0]))
        out.writeheader()
        out.writerows(rows)
    n=sum(r['match'] for r in rows)
    viewed=sum("suggestion viewed" in r["notes"] for r in rows)
    return f'Prior suggestions viewed on {viewed} rows. {n}/40 matched ({n/40:.1%}). Product {sum(r["match"] for r in rows if r["review_id"].startswith("P"))}/32. App {sum(r["match"] for r in rows if r["review_id"].startswith("A"))}/8.'
if __name__=='__main__': print(score())
