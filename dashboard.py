import os
import pandas as pd
import psycopg2
import streamlit as st
st.set_page_config(page_title='Shopee MY | Feedback',layout='wide')
st.caption('SHOPEE MALAYSIA   /   SELLER SUPPORT PILOT   •   2026')
st.title('Shopee MY | Product categories and reviewer profiles')
st.button('Refresh results')
if os.getenv('PILOT_LOCAL')=='1':
    import duckdb
    from pathlib import Path
    with duckdb.connect(str(Path(__file__).parent/'.pilot/dashboard.duckdb'),read_only=True) as con:
        data=con.execute('select * from gold.summary').df()
        profiles=con.execute('select * from gold.review_profiles').df()
    st.caption('Windows replay | dbt on DuckDB | local validation')
else:
    try:
        with psycopg2.connect(host='db',dbname='pilot',user='analyst',password=os.environ['ANALYST_PASSWORD']) as conn,conn.cursor() as cur:
            cur.execute('select channel,topic,segment,holiday,n,votes from gold.summary')
            data=pd.DataFrame(cur.fetchall(),columns='channel topic segment holiday n votes'.split())
            cur.execute('select * from gold.review_profiles')
            profiles=pd.DataFrame(cur.fetchall(),columns=[col.name for col in cur.description])
    except psycopg2.Error:
        st.info('Gold is unavailable. Check the DAG and refresh after verify_access.')
        st.stop()
prod=data[data.channel=='Product']
neg=prod[prod.segment=='Negative']
apps=data[data.channel=='App']
near=apps[apps.segment=='Near holiday']
a,b,c=st.columns(3)
a.metric('Usable product reviews',int(prod.n.sum()))
b.metric('With a negative opinion',int(neg.n.sum()))
c.metric('App summaries near holidays',f'{near.n.sum()} / {apps.n.sum()}')
original,demo=st.tabs(['Original sample  ·  Mixed products & app','Simulated  ·  Clothing'])
with demo:
    st.subheader('Clothing reviews by item and reviewer')
    st.warning('Simulation only  ·  1,200 fictional reviews from 400 fictional profiles. These examples test filters and do not measure Shopee customer behaviour.')
    sample=profiles[profiles.origin=='Simulated'].copy()
    left,mid,right=st.columns(3)
    sub=left.selectbox('Clothing type',['All clothing']+sorted(sample.subcategory.unique()))
    age=mid.selectbox('Reviewer age',['All ages']+sorted(sample.age_band.unique()))
    region=right.selectbox('Region',['All regions']+sorted(sample.region.unique()))
    for field,value in [('subcategory',sub),('age_band',age),('region',region)]:
        if not value.startswith('All '):
            sample=sample[sample[field]==value]
    a,b,c,d=st.columns(4)
    a.metric('Simulated reviews',f'{len(sample):,}')
    b.metric('Fictional reviewers',sample.reviewer_code.nunique())
    c.metric('Mean rating',f'{sample.stars.mean():.2f} / 5' if len(sample) else '—')
    d.metric('1–2 star reviews',int((sample.stars<=2).sum()))
    if sample.empty:
        st.info('No matches. Choose a wider age band or region.')
    else:
        st.bar_chart(sample.groupby('subcategory').size().rename('Reviews'),horizontal=True,color='#B56034')
    st.markdown('#### Fictional reviewer profiles')
    person=st.selectbox('Reviewer code',['All reviewers']+sorted(sample.reviewer_code.unique()))
    if person!='All reviewers':
        sample=sample[sample.reviewer_code==person]
    cols=['reviewer_code','age_band','region','item_code','subcategory','garment_size','stars','origin']
    st.dataframe(sample[cols].sort_values('reviewer_code'),hide_index=True,use_container_width=True)
with original:
    st.subheader('Which products can we identify?')
    observed=profiles[profiles.channel_id=='Product']
    known=observed[observed.category!='Unknown']
    st.caption(f'{len(known)} of {len(observed)} have product clues. These are inferred categories. Product reviewer details were not supplied.')
    st.dataframe(known[['review_id','category','subcategory','evidence']].sort_values('category'),hide_index=True,use_container_width=True,height=220)
    st.subheader('App reviewer information')
    st.caption('Local display codes replace usernames. View language describes the interface. No age, location or buyer status was supplied.')
    st.dataframe(profiles.loc[profiles.channel_id=='App',['reviewer_code','view_locale','votes']].sort_values('reviewer_code'),hide_index=True,use_container_width=True)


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
    st.info('Small convenience sample. Product dates are unknown. The calendar comparison cannot establish a holiday effect.')
