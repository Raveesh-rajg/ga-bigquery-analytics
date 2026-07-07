-- =============================================================================
-- stg_ga_sessions — one row per session, nested GA fields flattened.
--
-- Why this model exists: everything downstream should be able to treat GA
-- like a normal table. All UNNEST-free session-scope flattening happens here,
-- exactly once. Notes that matter:
--   * revenue fields arrive scaled by 1e6 (micro-units) -> divided out here;
--   * _TABLE_SUFFIX predicate is the ONLY thing standing between you and a
--     full scan of 366 daily shards — it is required, var-driven, and any
--     widening of the range is a deliberate vars change, not an edit;
--   * fullVisitorId is the user key; visitId alone is NOT unique (it's a
--     timestamp that can collide across users) — the session key is the
--     concatenation.
-- =============================================================================

with sessions as (

    select
        concat(fullVisitorId, '-', cast(visitId as string)) as session_key,
        fullVisitorId                                       as visitor_id,
        parse_date('%Y%m%d', date)                          as session_date,
        timestamp_seconds(visitStartTime)                   as session_start_at,
        visitNumber                                         as visit_number,
        visitNumber = 1                                     as is_first_visit,

        -- acquisition
        channelGrouping                                     as channel_grouping,
        trafficSource.source                                as traffic_source,
        trafficSource.medium                                as traffic_medium,
        trafficSource.campaign                              as campaign,

        -- device / geo
        device.deviceCategory                               as device_category,
        geoNetwork.country                                  as country,

        -- session totals (nested RECORD, null-safe)
        coalesce(totals.pageviews, 0)                       as pageviews,
        coalesce(totals.hits, 0)                            as total_hits,
        coalesce(totals.bounces, 0) = 1                     as is_bounce,
        coalesce(totals.transactions, 0)                    as transactions,
        coalesce(totals.transactionRevenue, 0) / 1e6        as transaction_revenue,
        coalesce(totals.newVisits, 0) = 1                   as is_new_visitor,
        coalesce(totals.timeOnSite, 0)                      as time_on_site_seconds

    from {{ source('ga_sample', 'ga_sessions') }}
    where _TABLE_SUFFIX between '{{ var("ga_start_date") }}'
                            and '{{ var("ga_end_date") }}'
)

select * from sessions
