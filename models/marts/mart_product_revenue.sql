-- =============================================================================
-- mart_product_revenue — date x product: purchased revenue, quantity, and the
-- product-level view->purchase rate. Powers the "what actually sells" page.
-- Only 'purchase' actions carry productRevenue; views/carts are counted as
-- interest signals.
-- =============================================================================

select
    session_date,
    product_sku,
    product_name,
    product_category,

    countif(ecommerce_action = 'product_detail_view')          as detail_views,
    countif(ecommerce_action = 'add_to_cart')                  as add_to_carts,
    countif(ecommerce_action = 'purchase')                     as purchases,
    sum(if(ecommerce_action = 'purchase', product_quantity, 0)) as units_sold,
    round(sum(if(ecommerce_action = 'purchase', product_revenue, 0)), 2) as revenue,

    safe_divide(
        countif(ecommerce_action = 'purchase'),
        countif(ecommerce_action = 'product_detail_view')
    ) as view_to_purchase_rate

from {{ ref('stg_ga_hit_products') }}
group by 1, 2, 3, 4
