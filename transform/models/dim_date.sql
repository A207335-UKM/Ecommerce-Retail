select distinct review_date as date_id, holiday, offset_days,
 holiday is not null as in_window
from {{ source('silver','reviews') }} where review_date is not null
