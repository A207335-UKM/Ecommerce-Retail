select distinct channel as channel_id, channel as channel_name from {{ source('silver','reviews') }}
