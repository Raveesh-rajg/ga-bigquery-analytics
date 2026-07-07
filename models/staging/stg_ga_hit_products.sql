-- =============================================================================
-- stg_ga_hit_products — one row per (session, hit, product): the funnel grain.
--
-- Double UNNEST: hits is REPEATED within a session; product is REPEATED within
-- a hit. eCommerceAction.action_type is a STRING enum ('2' = product detail
-- view, '3' = add to cart, '5' = checkout, '6' = purchase) — mapped to names
-- here so no downstream model ever handles magic strings.
--
-- CROSS JOIN UNNEST drops sessions with zero hits/products — correct for a
-- funnel model (those sessions can't be in any funnel stage), but it's why
-- traffic metrics come from stg_ga_sessions, never from this model.
-- =============================================================================

with hit_products as (

    select
        concat(s.fullVisitorId, '-', cast(s.visitId as string)) as session_key,
        s.fullVisitorId                                         as visitor_id,
        parse_date('%Y%m%d', s.date)                            as session_date,
        h.hitNumber                                             as hit_number,

        case h.eCommerceAction.action_type
            when '1' then 'product_list_click'
            when '2' then 'product_detail_view'
            when '3' then 'add_to_cart'
            when '4' then 'remove_from_cart'
            when '5' then 'checkout'
            when '6' then 'purchase'
            when '7' then 'refund'
            else 'other'
        end                                                     as ecommerce_action,

        p.productSKU                                            as product_sku,
        p.v2ProductName                                         as product_name,
        p.v2ProductCategory                                     as product_category,
        coalesce(p.productRevenue, 0) / 1e6                     as product_revenue,
        coalesce(p.productQuantity, 0)                          as product_quantity,
        h.transaction.transactionId                             as transaction_id

    from {{ source('ga_sample', 'ga_sessions') }} s
    cross join unnest(s.hits) as h
    cross join unnest(h.product) as p
    where s._TABLE_SUFFIX between '{{ var("ga_start_date") }}'
                              and '{{ var("ga_end_date") }}'
      and h.eCommerceAction.action_type in ('1','2','3','4','5','6','7')
)

select * from hit_products
