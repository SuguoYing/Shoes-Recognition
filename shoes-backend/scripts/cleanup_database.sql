-- ========================================
-- 数据库表清理脚本
-- ========================================
-- 说明：删除与当前代码不匹配的多余表
-- 保留的表：users, user_activities, recognition_tasks
-- ========================================

-- 开始事务（确保数据安全）
START TRANSACTION;

-- ========================================
-- 1. 删除批量识别相关表
-- ========================================
-- recognition_batches 表已在代码中删除
DROP TABLE IF EXISTS recognition_batches;

-- ========================================
-- 2. 删除社区功能相关表
-- ========================================
-- 这些表在代码中已不存在
DROP TABLE IF EXISTS comments;
DROP TABLE IF EXISTS post_likes;
DROP TABLE IF EXISTS posts;

-- ========================================
-- 3. 删除洗鞋店铺相关表
-- ========================================
-- shoe_shops 表在代码中已不存在
DROP TABLE IF EXISTS shoe_shops;

-- ========================================
-- 4. 删除洗涤方案相关表
-- ========================================
-- 这些表在代码中已不存在
DROP TABLE IF EXISTS washing_plan_favorites;
DROP TABLE IF EXISTS washing_plan_ratings;
DROP TABLE IF EXISTS washing_plans;

-- ========================================
-- 验证保留的表
-- ========================================
-- 应该保留以下 3 个表：
-- - users
-- - user_activities  
-- - recognition_tasks

-- 提交事务
COMMIT;

-- ========================================
-- 查看当前所有表（验证结果）
-- ========================================
-- SHOW TABLES;

-- ========================================
-- 备选方案：如果不想删除表，可以注释掉上面的 DROP 语句
-- 使用下面的 ALTER TABLE 语句修改表结构
-- ========================================

-- 示例：如果要保留 recognition_batches 但修改结构
-- ALTER TABLE recognition_batches 
-- DROP FOREIGN KEY IF EXISTS recognition_batches_ibfk_1;

-- 示例：如果要保留 posts 表但修改结构
-- ALTER TABLE posts 
-- DROP FOREIGN KEY IF EXISTS posts_ibfk_1;
