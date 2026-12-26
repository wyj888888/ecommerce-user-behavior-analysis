-- ============================================================
-- 核心指标 SQL 版（SQLite 方言，Python 内置 sqlite3 即可运行）
-- 与 pandas 双通道复算，结果必须完全一致
-- 表 user_behavior 由 notebook 中 df.to_sql() 建入内存库
-- 列: user_id, item_id, category_id, behavior, timestamp
--     timestamp 为 UTC 秒级时间戳
-- ============================================================

-- ① 行为分布  <=>  df['behavior'].value_counts()
SELECT behavior,
       COUNT(*) AS cnt,
       ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) AS pct
FROM   user_behavior
GROUP  BY behavior
ORDER  BY cnt DESC;

-- ② 总用户数  <=>  df['user_id'].nunique()
SELECT COUNT(DISTINCT user_id) AS uv
FROM   user_behavior;

-- ③ 购买用户数
SELECT COUNT(DISTINCT user_id) AS buyers
FROM   user_behavior
WHERE  behavior = 'buy';

-- ④ 事件购买转化率 = 购买次数 / 点击次数
SELECT ROUND(SUM(CASE WHEN behavior = 'buy' THEN 1 ELSE 0 END) * 1.0
           / NULLIF(SUM(CASE WHEN behavior = 'pv' THEN 1 ELSE 0 END), 0), 4)
       AS event_buy_rate
FROM   user_behavior;

-- ⑤ 脏时间戳排查：官方窗口为 2017-11-25 ~ 2017-12-03（北京时间）
--    对应 UTC 秒级区间 [1511539200, 1512316800)
SELECT COUNT(*) AS dirty_rows
FROM   user_behavior
WHERE  timestamp < 1511539200
    OR timestamp >= 1512316800;

-- ⑥ 每日活跃（按北京时间归日）
--    timestamp 是整数秒，SQLite 需先用 'unixepoch' 解释再叠加时区偏移
SELECT DATE(timestamp, 'unixepoch', '+8 hour') AS biz_date,
       COUNT(*)                                AS actions,
       COUNT(DISTINCT user_id)                 AS dau
FROM   user_behavior
GROUP  BY biz_date
ORDER  BY biz_date;
