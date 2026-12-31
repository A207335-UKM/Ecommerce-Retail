from core import *
import hashlib, os, sys, urllib.request
from io import BytesIO
BASE=Path(__file__).resolve().parent
key=os.getenv('BATCH','manual').replace(':','-')
def bucket():
    from minio import Minio
    return Minio('store:9000',access_key=os.environ['STORE_USER'],
                 secret_key=os.environ['STORE_PASSWORD'],secure=False)
def put(name,data):
    client=bucket()
    if not client.bucket_exists('pilot'):
        client.make_bucket('pilot')
    client.put_object('pilot',key+'/'+name,BytesIO(data),len(data))
def get(name):
    r=bucket().get_object('pilot',key+'/'+name)
    try: return r.read()
    finally:
        r.close()
        r.release_conn()
def collect():
    put('bronze/feedback.xlsx',(BASE/'data/Shopee_MY_Data.xlsx').read_bytes())
    with urllib.request.urlopen(API,timeout=40) as r:
        put('bronze/calendar.json',r.read())
    print('Stored workbook and live calendar in private bronze storage')
def prepare():
    w=sheets(get('bronze/feedback.xlsx'))
    h=get('bronze/calendar.json')
    stats=json.dumps(profile(w,h),indent=2)
    print(stats)
    put('quality/profile.json',stats.encode())
    put('quality/excluded.csv',w['Exclusions'].to_csv(index=False).encode())
    df=clean(w,h)
    details=context(w)
    require(set(df.review_id)==set(details.review_id) and details.review_id.is_unique,'metadata coverage')
    put('silver/context.json',details.to_json(orient='records').encode())
    put('silver/reviews.json',df.to_json(orient='records',date_format='iso').encode())
def model():
    folder=Path(os.getenv('MODEL_DIR','model'))
    folder.mkdir(exist_ok=True,parents=True)
    for name,remote,sha in [
        ('model.onnx','onnx/model_quint8_avx2.onnx','98a01d88b7de996cdea58c32ca71208c09968d143798814b2ea09d3439dc334f'),
        ('tokenizer.json','tokenizer.json','2c3387be76557bd40970cec13153b3bbf80407865484b209e655e5e4729076b8')]:
        path=folder/name
        if not path.exists() or hashlib.sha256(path.read_bytes()).hexdigest()!=sha:
            urllib.request.urlretrieve('https://huggingface.co/'+MODEL+'/resolve/main/'+remote,path)
        require(hashlib.sha256(path.read_bytes()).hexdigest()==sha,'model hash changed')
    return folder
def db(user):
    import psycopg2
    return psycopg2.connect(host=os.getenv('PILOT_DB_HOST','db'),port=int(os.getenv('PILOT_DB_PORT','5432')),dbname=os.getenv('PILOT_DB_NAME','pilot'),user=user,password=os.environ[user.upper()+'_PASSWORD'])
def embed():
    from psycopg2.extras import execute_values
    base=pd.DataFrame(json.loads(get('silver/reviews.json')))
    # Encode separately so new examples cannot alter the pilot's batch composition.
    folder=model()
    df=pd.concat([enrich(base[base.channel!='Demo'],folder),enrich(base[base.channel=='Demo'],folder)],ignore_index=True)
    meta=json.loads(get('silver/context.json'))
    rows=[tuple(json.dumps(v) if isinstance(v,list) else v for v in row.values())
          for row in json.loads(df.to_json(orient='records',double_precision=14))]
    with db('engineer') as conn, conn.cursor() as c:
        c.execute('''CREATE TABLE IF NOT EXISTS silver.review_context (
          review_id text primary key, origin text not null, category text not null, subcategory text not null,
          evidence text, reviewer_code text, view_locale text, age_band text, region text,
          item_code text, garment_size text, stars integer check(stars between 1 and 5))''')
        c.execute('DELETE FROM silver.review_context')
        execute_values(c,'INSERT INTO silver.review_context VALUES %s',[tuple(r.values()) for r in meta])
        c.execute('DELETE FROM silver.reviews')
        execute_values(c,'INSERT INTO silver.reviews VALUES %s',rows)
        c.execute('SELECT count(*) FROM silver.reviews WHERE vector_dims(embedding)=384')
        require(c.fetchone()[0]==len(df)==1294,'incomplete vectors')
        print('Stored all',len(df),'reviews')
def access():
    import psycopg2
    with db('engineer') as conn, conn.cursor() as c:
        c.execute('select count(*) from silver.reviews')
        require(c.fetchone()[0]==1294,'engineer read')
    conn=db('analyst')
    conn.autocommit=True
    with conn.cursor() as c:
        c.execute('select sum(n) from gold.summary')
        require(c.fetchone()[0]==94,'aggregate access')
        c.execute("select count(*),count(distinct reviewer_code) from gold.review_profiles where origin='Simulated'")
        require(c.fetchone()==(1200,400),'demo access')
        for sql in ['select * from silver.review_context limit 0','delete from gold.review_profiles where false','select * from silver.reviews limit 0','select * from gold.fct_review limit 0',
                    'delete from gold.summary where false']:
            try: c.execute(sql)
            except psycopg2.errors.InsufficientPrivilege: continue
            raise RuntimeError('excessive permissions')
    print('Analyst Gold reads and five denials passed')
if __name__=='__main__':
    dict(collect=collect,prepare=prepare,embed=embed,access=access,model=model)[sys.argv[1]]()
