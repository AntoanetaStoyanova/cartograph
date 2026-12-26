-- Exemplaires dont l'historique est impossible : pas exactement un ajout, un événement
-- avant l'ajout ou après le retrait, deux événements à la même heure, deux propriétaires,
-- un retrait daté avant l'acquisition.
with

events as (

    select
        item_id,
        user_id,
        event_type,
        recorded_at,
        event_date,
        min(recorded_at) filter (where event_type = 'add')
            over (partition by item_id) as added_at,
        min(recorded_at) filter (where event_type = 'remove')
            over (partition by item_id) as removed_at
    from {{ ref('stg_collection') }}

)

select item_id
from events
group by item_id
having
    count(*) filter (where event_type = 'add') != 1
    or bool_or(recorded_at < added_at)
    or bool_or(recorded_at > removed_at)
    or count(distinct recorded_at) != count(*)
    or count(distinct user_id) != 1
    or max(event_date) filter (where event_type = 'remove')
    < arg_max(event_date, recorded_at) filter (where event_type != 'remove')
