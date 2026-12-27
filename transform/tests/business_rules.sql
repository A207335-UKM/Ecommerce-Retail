select review_id from {{ ref('fct_review') }}
where votes < 0 or negative_opinions < 0 or abs(similarity)>1.00001
 or (channel_id='App' and (date_id is null or votes is null or negative_opinions is not null))
 or (channel_id='Product' and (date_id is not null or votes is not null or negative_opinions is null))
