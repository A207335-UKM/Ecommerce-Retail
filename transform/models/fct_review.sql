select r.review_id, t.topic_id, c.channel_id, d.date_id,
 r.neg as negative_opinions, r.votes, r.similarity
from {{ source('silver','reviews') }} r
left join {{ ref('dim_channel') }} c on r.channel=c.channel_id
left join {{ ref('dim_topic') }} t on r.topic=t.topic_id
left join {{ ref('dim_date') }} d on r.review_date=d.date_id
