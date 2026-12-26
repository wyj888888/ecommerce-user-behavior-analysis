-- ============================================================
-- 多级转化漏斗（面试高频考点）
-- 思路: CASE WHEN 打 0/1 标签 -> GROUP BY user_id 用 MAX 压成"该用户是否做过"
--       -> 外层 SUM 即人数（0/1 求和 = 计数），天然按人去重
-- 一个用户点击 100 次，MAX 之后仍是 1，因此不受重复行为干扰
-- ============================================================

WITH t AS (
    SELECT user_id,
           MAX(CASE WHEN behavior = 'pv'   THEN 1 ELSE 0 END) AS has_pv,
           MAX(CASE WHEN behavior = 'fav'  THEN 1 ELSE 0 END) AS has_fav,
           MAX(CASE WHEN behavior = 'cart' THEN 1 ELSE 0 END) AS has_cart,
           MAX(CASE WHEN behavior = 'buy'  THEN 1 ELSE 0 END) AS has_buy
    FROM   user_behavior
    GROUP  BY user_id
)
SELECT SUM(has_pv)                                AS pv_users,
       SUM(has_cart)                              AS cart_users,
       SUM(has_buy)                               AS buy_users,
       ROUND(SUM(has_cart) * 1.0 / SUM(has_pv),  4) AS pv_to_cart_rate,
       ROUND(SUM(has_buy)  * 1.0 / SUM(has_cart), 4) AS cart_to_buy_rate,
       ROUND(SUM(has_buy)  * 1.0 / SUM(has_pv),  4) AS pv_to_buy_rate
FROM   t;

-- 预期结果（200 万行随机抽样、清洗后）:
--   pv_users   = 677,699
--   cart_users =  96,268   -> pv_to_cart_rate   = 0.1421
--   buy_users  =  38,388   -> cart_to_buy_rate  = 0.3988
--                            -> pv_to_buy_rate  = 0.0566
--
-- 业务读法: 最大流失发生在"点击 -> 加购"，85.8% 的点击用户未产生加购；
--           加购是最强购买信号，近四成加购用户最终下单。
