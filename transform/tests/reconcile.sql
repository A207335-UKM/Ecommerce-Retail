select 1 where (select count(*) from {{ source('silver','reviews') }}) <> (select count(*) from {{ ref('fct_review') }})
or (select sum(n) from {{ ref('summary') }}) <> 1068
