-- AI 创作运营管理平台 V2 DDL (MySQL 8+)

CREATE DATABASE IF NOT EXISTS `ai_creative_platform` DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE `ai_creative_platform`;

CREATE TABLE IF NOT EXISTS `user` (
  `id` BIGINT PRIMARY KEY AUTO_INCREMENT,
  `username` VARCHAR(64) NOT NULL UNIQUE,
  `password_hash` VARCHAR(255) NOT NULL,
  `role` VARCHAR(32) NOT NULL DEFAULT 'editor',
  `status` TINYINT NOT NULL DEFAULT 1,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS `ai_call_log` (
  `id` BIGINT PRIMARY KEY AUTO_INCREMENT,
  `request_id` VARCHAR(128) NOT NULL,
  `provider` VARCHAR(64) NOT NULL,
  `model_name` VARCHAR(128) NOT NULL,
  `agent_id` VARCHAR(64) NULL,
  `session_id` VARCHAR(128) NULL,
  `start_time` DATETIME NOT NULL,
  `end_time` DATETIME NULL,
  `latency_ms` DECIMAL(12,2) NULL,
  `status` VARCHAR(16) NOT NULL DEFAULT 'success',
  `http_code` INT NULL,
  `error_code` VARCHAR(64) NULL,
  `error_message` TEXT NULL,
  `input_tokens` INT NULL,
  `output_tokens` INT NULL,
  `total_tokens` INT NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY `uk_request_id` (`request_id`),
  KEY `idx_acl_start_time` (`start_time`),
  KEY `idx_acl_model_time` (`model_name`, `start_time`),
  KEY `idx_acl_status_time` (`status`, `start_time`),
  KEY `idx_acl_agent_time` (`agent_id`, `start_time`)
);

CREATE TABLE IF NOT EXISTS `ai_call_agg_minute` (
  `id` BIGINT PRIMARY KEY AUTO_INCREMENT,
  `bucket_time` DATETIME NOT NULL,
  `provider` VARCHAR(64) NOT NULL,
  `model_name` VARCHAR(128) NOT NULL,
  `agent_id` VARCHAR(64) NULL,
  `total_calls` INT NOT NULL DEFAULT 0,
  `success_calls` INT NOT NULL DEFAULT 0,
  `failed_calls` INT NOT NULL DEFAULT 0,
  `avg_latency_ms` DECIMAL(12,2) NULL,
  `p95_latency_ms` DECIMAL(12,2) NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY `uk_bucket_model_agent` (`bucket_time`, `provider`, `model_name`, `agent_id`),
  KEY `idx_acam_bucket_time` (`bucket_time`),
  KEY `idx_acam_model_bucket` (`model_name`, `bucket_time`)
);

CREATE TABLE IF NOT EXISTS `novel` (
  `id` BIGINT PRIMARY KEY AUTO_INCREMENT,
  `source` VARCHAR(32) NOT NULL DEFAULT 'mo_bai',
  `source_task_id` VARCHAR(128) NULL,
  `title` VARCHAR(255) NOT NULL,
  `summary` TEXT NULL,
  `category` VARCHAR(64) NULL,
  `tags` TEXT NULL,
  `status` VARCHAR(32) NOT NULL DEFAULT 'draft',
  `cover_url` VARCHAR(512) NULL,
  `created_by` BIGINT NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  KEY `idx_novel_title` (`title`),
  KEY `idx_novel_status` (`status`)
);

CREATE TABLE IF NOT EXISTS `novel_outline` (
  `id` BIGINT PRIMARY KEY AUTO_INCREMENT,
  `novel_id` BIGINT NOT NULL,
  `world_setting` TEXT NULL,
  `character_design` TEXT NULL,
  `main_conflict` TEXT NULL,
  `volume_structure` TEXT NULL,
  `extra` TEXT NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY `uk_novel_outline_novel_id` (`novel_id`)
);

CREATE TABLE IF NOT EXISTS `novel_chapter` (
  `id` BIGINT PRIMARY KEY AUTO_INCREMENT,
  `novel_id` BIGINT NOT NULL,
  `chapter_no` INT NOT NULL DEFAULT 0,
  `title` VARCHAR(255) NOT NULL DEFAULT '',
  `content` TEXT NULL,
  `word_count` INT NOT NULL DEFAULT 0,
  `status` VARCHAR(32) NOT NULL DEFAULT 'draft',
  `current_version` INT NOT NULL DEFAULT 1,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  KEY `idx_nc_novel_chapter_no` (`novel_id`, `chapter_no`)
);

CREATE TABLE IF NOT EXISTS `novel_chapter_version` (
  `id` BIGINT PRIMARY KEY AUTO_INCREMENT,
  `chapter_id` BIGINT NOT NULL,
  `version_no` INT NOT NULL DEFAULT 1,
  `title` VARCHAR(255) NOT NULL DEFAULT '',
  `content` TEXT NULL,
  `word_count` INT NOT NULL DEFAULT 0,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  KEY `idx_ncv_chapter_id` (`chapter_id`)
);

CREATE TABLE IF NOT EXISTS `content_relation` (
  `id` BIGINT PRIMARY KEY AUTO_INCREMENT,
  `source_type` VARCHAR(32) NOT NULL DEFAULT 'chapter',
  `source_id` BIGINT NOT NULL,
  `target_type` VARCHAR(32) NOT NULL DEFAULT 'illustration',
  `target_id` BIGINT NOT NULL,
  `target_url` VARCHAR(512) NULL,
  `target_name` VARCHAR(255) NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  KEY `idx_cr_source` (`source_type`, `source_id`),
  KEY `idx_cr_target` (`target_type`, `target_id`)
);

CREATE TABLE IF NOT EXISTS `sync_task` (
  `id` BIGINT PRIMARY KEY AUTO_INCREMENT,
  `source` VARCHAR(32) NOT NULL DEFAULT 'qwenpaw',
  `sync_type` VARCHAR(32) NOT NULL DEFAULT 'call_log',
  `status` VARCHAR(20) NOT NULL DEFAULT 'pending',
  `started_at` DATETIME NULL,
  `ended_at` DATETIME NULL,
  `processed_count` INT NOT NULL DEFAULT 0,
  `success_count` INT NOT NULL DEFAULT 0,
  `failed_count` INT NOT NULL DEFAULT 0,
  `error_message` TEXT NULL,
  `extra` TEXT NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);
