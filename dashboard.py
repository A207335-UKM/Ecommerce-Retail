import os
import pandas as pd
import psycopg2
import streamlit as st
st.set_page_config(page_title='Shopee MY | Feedback',layout='wide')
st.caption('SHOPEE MALAYSIA   /   SELLER SUPPORT PILOT   •   2026')
st.title('What should the seller fix first?')
st.button('Refresh results')
if os.getenv('PILOT_LOCAL')=='1':
    import duckdb
    from pathlib import Path
    with duckdb.connect(str(Path(__file__).parent/'.pilot/dashboard.duckdb'),read_only=True) as con:
        data=con.execute('select * from gold.summary').df()
        profiles=con.execute('select * from gold.review_profiles').df()
    st.caption('Windows replay | dbt on DuckDB | Gold tables')
else:
    try:
        with psycopg2.connect(host='db',dbname='pilot',user='analyst',password=os.environ['ANALYST_PASSWORD']) as conn,conn.cursor() as cur:
            cur.execute('select channel,topic,segment,holiday,n,votes from gold.summary')
            data=pd.DataFrame(cur.fetchall(),columns='channel topic segment holiday n votes'.split())
            cur.execute('select * from gold.review_profiles')
            profiles=pd.DataFrame(cur.fetchall(),columns=[c.name for c in cur.description])
    except psycopg2.Error:
        st.info('Gold is unavailable. Check the DAG and refresh after verify_access.')
        st.stop()
prod=data[data.channel=='Product']
neg=prod[prod.segment=='Negative']
apps=data[data.channel=='App']
near=apps[apps.segment=='Near holiday']
a,b,c=st.columns(3)
a.metric('Product reviews',f'{int(prod.n.sum()):,}')
b.metric('With a negative opinion',int(neg.n.sum()))
c.metric('App summaries near holidays',f'{near.n.sum()} / {apps.n.sum()}')
l,r=st.columns(2)
with l:
    st.subheader('Product complaints')
    counts=neg.groupby('topic').n.sum().sort_values(ascending=False)
    st.bar_chart(counts,horizontal=True,color='#08786F')
    st.write('Review first: '+', '.join(counts.index[:2])+'. Check the underlying examples before making changes.')
    st.caption('One model topic per negative review. Positive and neutral fragments are excluded from topic selection when a negative fragment exists.')
with r:
    st.subheader('App support')
    choice=st.radio('Distance from a nationwide holiday',['Near holiday','Outside'],horizontal=True)
    selected=apps[apps.segment==choice]
    st.dataframe(selected[['topic','holiday','n','votes']].sort_values('n',ascending=False),hide_index=True,use_container_width=True)
    st.caption('Near means within two days either side. Votes measure helpfulness. App topics include positive experiences.')
st.info('One duplicate product review was excluded. Product dates are unknown. The calendar comparison cannot establish a holiday effect.')

with st.expander('User comments and product details'):
    source=st.selectbox('Reviews',['Products · Original phrases','App · Original summaries'])
    channel='App' if source.startswith('App') else 'Product'
    rows=profiles[profiles.channel_id==channel].copy()
    if channel=='App':
        columns=['reviewer_code','comment_text','view_locale','votes']
        st.caption('Local codes replace aliases. Language describes the app view.')
    else:
        columns=['review_id','category','subcategory','comment_text']
        st.caption('These are original opinion phrases. Product users were not supplied. Categories are inferred from clues.')
    query=st.text_input('Search comments, category or reviewer code').strip()
    if query:
        rows=rows[rows[columns].fillna('').astype(str).apply(lambda c:c.str.contains(query,case=False,regex=False)).any(axis=1)]
    rows=rows.sort_values('review_id',key=lambda ids:ids.str[1:].astype(int))
    st.caption(f'{len(rows):,} records')
    if len(rows):
        st.write(rows.iloc[0].comment_text)
    st.dataframe(rows[columns],hide_index=True,use_container_width=True,
                 column_config={'comment_text':st.column_config.TextColumn('Comment',width='large')})
