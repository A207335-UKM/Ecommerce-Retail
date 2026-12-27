select distinct topic as topic_id, topic as topic_name from {{ source('silver','reviews') }}
