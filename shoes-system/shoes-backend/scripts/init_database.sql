-- =====================================================
-- 鞋子识别系统数据库初始化脚本
-- 数据库: MySQL 8.0+
-- 字符集: utf8mb4
-- =====================================================

-- 创建数据库
CREATE DATABASE IF NOT EXISTS shoe_recognition 
CHARACTER SET utf8mb4 
COLLATE utf8mb4_unicode_ci;

USE shoe_recognition;

-- 设置时区
SET GLOBAL time_zone = '+8:00';
SET time_zone = '+8:00';

-- =====================================================
-- 2.1 users（用户表）
-- =====================================================
CREATE TABLE IF NOT EXISTS users (
    user_id CHAR(36) PRIMARY KEY,
    username VARCHAR(50) NOT NULL,
    email VARCHAR(100) NULL,
    phone VARCHAR(20) NULL,
    password_hash VARCHAR(255) NOT NULL,
    nickname VARCHAR(50) NULL,
    avatar_url VARCHAR(500) NULL,
    role TINYINT NOT NULL DEFAULT 1 COMMENT '1-普通用户, 2-管理员, 3-超级管理员',
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    last_login_at DATETIME NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    UNIQUE INDEX idx_users_username (username),
    UNIQUE INDEX idx_users_email (email),
    INDEX idx_users_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户表';

-- =====================================================
-- 2.2 images（图片资源表）
-- =====================================================
CREATE TABLE IF NOT EXISTS images (
    image_id CHAR(36) PRIMARY KEY,
    user_id CHAR(36) NOT NULL COMMENT '逻辑外键→users',
    original_filename VARCHAR(255) NOT NULL,
    stored_filename VARCHAR(255) NOT NULL,
    file_path VARCHAR(500) NOT NULL,
    file_size_kb INT NULL,
    width_px INT NULL,
    height_px INT NULL,
    format VARCHAR(10) NULL,
    image_type VARCHAR(20) NOT NULL DEFAULT 'original' COMMENT 'original/crop/thumb',
    parent_image_id CHAR(36) NULL COMMENT '逻辑外键→images',
    is_deleted BOOLEAN NOT NULL DEFAULT FALSE,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    INDEX idx_images_user (user_id),
    INDEX idx_images_parent (parent_image_id),
    INDEX idx_images_type (image_type),
    INDEX idx_images_created (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='图片资源表';

-- =====================================================
-- 2.3 detection_tasks（检测任务主表）
-- =====================================================
CREATE TABLE IF NOT EXISTS detection_tasks (
    task_id CHAR(36) PRIMARY KEY,
    user_id CHAR(36) NOT NULL COMMENT '逻辑外键→users',
    original_image_id CHAR(36) NOT NULL COMMENT '逻辑外键→images',
    task_status VARCHAR(20) NOT NULL DEFAULT 'pending' COMMENT 'pending/processing/completed/failed/cancelled',
    current_stage VARCHAR(50) NULL,
    stage_progress TINYINT NOT NULL DEFAULT 0 COMMENT '阶段进度0-100',
    yolo_model_version VARCHAR(20) NULL,
    total_shoes_detected INT NOT NULL DEFAULT 0,
    total_processing_ms INT NULL,
    error_code VARCHAR(50) NULL,
    error_message TEXT NULL,
    client_info JSON NULL COMMENT '客户端信息',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    started_at DATETIME NULL,
    completed_at DATETIME NULL,
    
    INDEX idx_tasks_user (user_id),
    INDEX idx_tasks_user_created (user_id, created_at),
    INDEX idx_tasks_status (task_status),
    INDEX idx_tasks_image (original_image_id),
    INDEX idx_tasks_created (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='检测任务主表';

-- =====================================================
-- 2.4 user_supplements（用户补充信息表）
-- =====================================================
CREATE TABLE IF NOT EXISTS user_supplements (
    supplement_id CHAR(36) PRIMARY KEY,
    task_id CHAR(36) NOT NULL UNIQUE COMMENT '逻辑外键→detection_tasks',
    manual_material VARCHAR(50) NULL,
    manual_dirt_level VARCHAR(20) NULL COMMENT 'clean/light/medium/heavy/severe',
    manual_dirt_desc TEXT NULL,
    user_notes TEXT NULL,
    priority_flag BOOLEAN NOT NULL DEFAULT FALSE,
    is_used_in_llm BOOLEAN NOT NULL DEFAULT FALSE,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    UNIQUE INDEX idx_supplement_task (task_id),
    INDEX idx_supplement_material (manual_material),
    INDEX idx_supplement_created (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户补充信息表';

-- =====================================================
-- 2.5 shoe_instances（鞋实例表）
-- =====================================================
CREATE TABLE IF NOT EXISTS shoe_instances (
    instance_id CHAR(36) PRIMARY KEY,
    task_id CHAR(36) NOT NULL COMMENT '逻辑外键→detection_tasks',
    sequence_num INT NOT NULL DEFAULT 1,
    is_primary BOOLEAN NOT NULL DEFAULT FALSE,
    bbox_x DECIMAL(6,3) NULL,
    bbox_y DECIMAL(6,3) NULL,
    bbox_width DECIMAL(6,3) NULL,
    bbox_height DECIMAL(6,3) NULL,
    bbox_pixels JSON NULL COMMENT '像素坐标',
    cropped_image_id CHAR(36) NULL COMMENT '逻辑外键→images',
    yolo_confidence DECIMAL(5,4) NULL,
    final_shoe_type VARCHAR(50) NULL,
    final_brand VARCHAR(50) NULL,
    final_material VARCHAR(50) NULL,
    final_color VARCHAR(50) NULL,
    final_dirt_level VARCHAR(20) NULL,
    combined_confidence FLOAT NULL,
    correction_count INT NOT NULL DEFAULT 0,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    INDEX idx_instances_task (task_id),
    INDEX idx_instances_primary (task_id, is_primary),
    INDEX idx_instances_image (cropped_image_id),
    INDEX idx_instances_created (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='鞋实例表';

-- =====================================================
-- 2.6 model_inferences（子模型推理结果表）
-- =====================================================
CREATE TABLE IF NOT EXISTS model_inferences (
    inference_id CHAR(36) PRIMARY KEY,
    instance_id CHAR(36) NOT NULL COMMENT '逻辑外键→shoe_instances',
    model_type VARCHAR(20) NOT NULL COMMENT 'yolo/classifier/brand/material/color',
    model_version VARCHAR(20) NOT NULL,
    result_value VARCHAR(100) NULL,
    confidence DECIMAL(5,4) NULL,
    top_k_results JSON NULL,
    processing_ms INT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    INDEX idx_inference_instance (instance_id),
    INDEX idx_inference_type (model_type, model_version),
    INDEX idx_inference_created (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='子模型推理结果表';

-- =====================================================
-- 2.7 llm_suggestions（大模型建议表）
-- =====================================================
CREATE TABLE IF NOT EXISTS llm_suggestions (
    suggestion_id CHAR(36) PRIMARY KEY,
    instance_id CHAR(36) NOT NULL UNIQUE COMMENT '逻辑外键→shoe_instances',
    llm_model VARCHAR(50) NOT NULL,
    llm_input_context JSON NULL,
    input_token_count INT NULL,
    output_token_count INT NULL,
    content_markdown TEXT NULL COMMENT '完整洗涤保养方案（Markdown格式）',
    difficulty_level VARCHAR(20) NULL COMMENT 'easy/medium/hard/expert',
    estimated_time INT NULL COMMENT '预计耗时（分钟）',
    estimated_cost DECIMAL(8,2) NULL COMMENT '预计费用（元）',
    raw_llm_response TEXT NULL,
    regenerated_count INT NOT NULL DEFAULT 0,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    UNIQUE INDEX idx_suggestion_instance (instance_id),
    INDEX idx_suggestion_created (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='大模型建议表';

-- =====================================================
-- 2.8 user_corrections（用户纠正表）
-- =====================================================
CREATE TABLE IF NOT EXISTS user_corrections (
    correction_id CHAR(36) PRIMARY KEY,
    instance_id CHAR(36) NOT NULL COMMENT '逻辑外键→shoe_instances',
    user_id CHAR(36) NOT NULL COMMENT '逻辑外键→users',
    field_name VARCHAR(20) NOT NULL COMMENT 'shoe_type/brand/material/color/dirt_level',
    original_ai_value VARCHAR(100) NULL,
    user_corrected_value VARCHAR(100) NOT NULL,
    correction_reason TEXT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    INDEX idx_correction_instance (instance_id),
    INDEX idx_correction_user (user_id),
    INDEX idx_correction_field (field_name),
    INDEX idx_correction_created (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户纠正表';

-- =====================================================
-- 2.9 model_registry（模型注册表）
-- =====================================================
CREATE TABLE IF NOT EXISTS model_registry (
    model_id CHAR(36) PRIMARY KEY,
    model_type VARCHAR(20) NOT NULL COMMENT 'yolo/classifier/brand/material/color/llm',
    name VARCHAR(100) NOT NULL,
    version VARCHAR(20) NOT NULL,
    file_path VARCHAR(500) NULL,
    description TEXT NULL,
    is_default BOOLEAN NOT NULL DEFAULT FALSE,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    accuracy DECIMAL(5,4) NULL,
    total_inferences INT NOT NULL DEFAULT 0,
    config JSON NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    UNIQUE INDEX idx_model_type_version (model_type, version),
    INDEX idx_model_type_default (model_type, is_default),
    INDEX idx_model_created (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='模型注册表';

-- =====================================================
-- 2.10 user_favorites（用户收藏表）
-- =====================================================
CREATE TABLE IF NOT EXISTS user_favorites (
    favorite_id CHAR(36) PRIMARY KEY,
    user_id CHAR(36) NOT NULL COMMENT '逻辑外键→users',
    instance_id CHAR(36) NOT NULL COMMENT '逻辑外键→shoe_instances',
    favorite_type VARCHAR(20) NOT NULL DEFAULT 'favorite' COMMENT 'history/favorite',
    remark VARCHAR(255) NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    UNIQUE INDEX idx_fav_user_instance (user_id, instance_id),
    INDEX idx_fav_user (user_id),
    INDEX idx_fav_instance (instance_id),
    INDEX idx_fav_user_type (user_id, favorite_type),
    INDEX idx_fav_created (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户收藏表';

-- =====================================================
-- 初始化数据
-- =====================================================

-- 插入默认超级管理员 (密码: admin123)
INSERT INTO users (user_id, username, email, password_hash, nickname, role, is_active)
VALUES (
    'admin-0000-0000-0000-000000000001',
    'admin',
    'admin@shoecare.com',
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/X4.VTtYA/7.J6LlZy',
    '超级管理员',
    3,
    TRUE
) ON DUPLICATE KEY UPDATE username = username;

-- 插入默认模型注册记录
INSERT INTO model_registry (model_id, model_type, name, version, description, is_default, is_active) VALUES
('a0000000-0000-0000-0000-000000000001', 'yolo', 'YOLOv11n-Shoe', 'v2.0', '鞋子检测模型', TRUE, TRUE),
('a0000000-0000-0000-0000-000000000002', 'classifier', 'EfficientNet-B3', 'v2.1', '鞋型分类模型', TRUE, TRUE),
('a0000000-0000-0000-0000-000000000003', 'brand', 'BrandNet', 'v1.5', '品牌识别模型', TRUE, TRUE),
('a0000000-0000-0000-0000-000000000004', 'llm', 'GPT-4', 'latest', '大语言模型', TRUE, TRUE)
ON DUPLICATE KEY UPDATE name = name;

-- =====================================================
-- 完成
-- =====================================================
SELECT '数据库初始化完成！' AS message;
SELECT COUNT(*) AS table_count FROM information_schema.tables WHERE table_schema = 'shoe_recognition';
