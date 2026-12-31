{% if target.type == 'postgres' %}
{{ config(grants={'select':['analyst']}) }}
{% endif %}
select f.review_id, f.channel_id, f.votes, m.origin, m.category, m.subcategory,
       m.evidence, m.reviewer_code, m.view_locale, m.age_band, m.region, m.item_code,
       m.garment_size, m.stars, r.body as comment_text
from {{ ref('fct_review') }} f
join {{ source('silver','review_context') }} m on m.review_id=f.review_id
join {{ source('silver','reviews') }} r on r.review_id=f.review_id
