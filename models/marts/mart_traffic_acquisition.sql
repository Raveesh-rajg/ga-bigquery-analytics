-- =============================================================================
-- mart_traffic_acquisition — date x channel: sessions, users, engagement,
-- conversion. The Looker Studio "Acquisition" page reads only this table.
-- Session-scope only (built on stg_ga_sessions), so bounce/session counts are
-- not distorted by the hit-level unnesting.
-- =============================================================================

select
    session_date,
    channel_grouping,
    traffic_source,
    traffic_medium,
    device_category,

    count(*)                                            as sessions,
    count(distinct visitor_id)                          as users,
    countif(is_new_visitor)                             as new_users,
    countif(is_bounce)                                  as bounces,
    safe_divide(countif(is_bounce), count(*))           as bounce_rate,
    sum(pageviews)                                      as pageviews,
    safe_divide(sum(pageviews), count(*))               as pages_per_session,
    safe_divide(sum(time_on_site_seconds), count(*))    as avg_session_seconds,

    sum(transactions)                                   as transactions,
    round(sum(transaction_revenue), 2)                  as revenue,
    safe_divide(countif(transactions > 0), count(*))    as session_conversion_rate

from {{ ref('stg_ga_sessions') }}
group by 1, 2, 3, 4, 5
