with p as (select * from {{ ref('review_profiles') }})
select 1 where (select count(distinct review_id) from p) <> 2094
or (select count(*) from p where origin='Original') <> 94
or (select count(*) from p where channel_id='Demo') <> 2000
or (select count(distinct reviewer_code) from p where channel_id='Demo') <> 400
or (select count(*) from p where channel_id='Product' and category='Unknown') <> 64
or exists (select 1 from p where comment_text is null or trim(comment_text)='' or
 (channel_id='Demo' and (origin<>'Simulated' or category<>'Clothing' or stars is null or stars not between 1 and 5 or reviewer_code not like 'SIM-U%'))
 or (channel_id<>'Demo' and (origin<>'Original' or age_band is not null or region is not null or stars is not null))
 or (channel_id='Product' and reviewer_code is not null)
 or (channel_id='App' and (reviewer_code is null or view_locale is null)))
