with p as (select * from {{ ref('review_profiles') }})
select 1 where (select count(distinct review_id) from p) <> 1068
or (select count(*) from p where channel_id='Product') <> 1060
or (select count(*) from p where channel_id='App') <> 8
or (select count(*) from p where channel_id='Product' and category='Unknown') <> 915
or exists (select 1 from p where comment_text is null or trim(comment_text)='' or origin<>'Original'
 or (channel_id='Product' and reviewer_code is not null)
 or (channel_id='App' and (reviewer_code is null or view_locale is null)))
