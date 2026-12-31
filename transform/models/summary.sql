{% if target.type == 'postgres' %}
{{ config(grants={'select':['analyst']}) }}
{% endif %}
select c.channel_name as channel,t.topic_name as topic,
 case when c.channel_name='Product' then
   case when f.negative_opinions>0 then 'Negative' else 'No negative' end
   when d.in_window then 'Near holiday' else 'Outside' end as segment,
 d.holiday, count(*) as n, sum(f.votes) as votes
from {{ ref('fct_review') }} f
join {{ ref('dim_channel') }} c using(channel_id)
join {{ ref('dim_topic') }} t using(topic_id)
left join {{ ref('dim_date') }} d using(date_id)
where c.channel_name in ('Product','App')
group by 1,2,3,4