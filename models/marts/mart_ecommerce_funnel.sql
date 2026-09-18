-- =============================================================================
-- mart_ecommerce_funnel — date x device: SESSION-counted funnel stages
-- (detail view -> add to cart -> checkout -> purchase) + step conversion.
--
-- Session-counted, not hit-counted, deliberately: "1,000 add-to-carts" could
-- be 1,000 sessions or 20 enthusiastic ones. Funnel percentages only mean
-- something at a consistent unit, and the unit stakeholders assume is
-- sessions. (This mirrors the pooled-vs-segment lesson from the A/B project:
-- the denominator is the analysis.)
-- =============================================================================

with stage_flags as (

    select
        session_key,
        session_date,
        countif(ecommerce_action = 'product_detail_view') > 0 as viewed_product,
        countif(ecommerce_action = 'add_to_cart')         > 0 as added_to_cart,
        countif(ecommerce_action = 'checkout')            > 0 as reached_checkout,
        countif(ecommerce_action = 'purchase')            > 0 as purchased
    from {{ ref('stg_ga_hit_products') }}
    group by 1, 2
),

with_device as (
    select
        f.*,
        s.device_category,
        s.channel_grouping
    from stage_flags f
    join {{ ref('stg_ga_sessions') }} s using (session_key)
)

select
    session_date,
    device_category,
    channel_grouping,

    countif(viewed_product)   as sessions_product_view,
    countif(viewed_product and added_to_cart) as sessions_add_to_cart,
    countif(viewed_product and added_to_cart and reached_checkout) as sessions_checkout,
    countif(viewed_product and added_to_cart and reached_checkout and purchased) as sessions_purchase,

    -- Closed, session-level co-occurrence funnel. This does not claim event ordering.
    safe_divide(countif(viewed_product and added_to_cart), countif(viewed_product)) as view_to_cart_rate,
    safe_divide(countif(viewed_product and added_to_cart and reached_checkout), countif(viewed_product and added_to_cart)) as cart_to_checkout_rate,
    safe_divide(countif(viewed_product and added_to_cart and reached_checkout and purchased), countif(viewed_product and added_to_cart and reached_checkout)) as checkout_to_purchase_rate,
    safe_divide(countif(viewed_product and added_to_cart and reached_checkout and purchased), countif(viewed_product)) as view_to_purchase_rate

from with_device
group by 1, 2, 3
