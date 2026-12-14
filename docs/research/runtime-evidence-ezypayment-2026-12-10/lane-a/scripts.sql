/*
 * Copyright 2026 youngmonkeys.org
 * 
 * Licensed under the ezyplatform, Version 1.0.0 (the "License");
 * you may not use this file except in compliance with the License.
 * You may obtain a copy of the License at
 * 
 *     https://youngmonkeys.org/licenses/ezyplatform-1.0.0.txt
 * 
 * Unless required by applicable law or agreed to in writing, software
 * distributed under the License is distributed on an "AS IS" BASIS,
 * WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
 * See the License for the specific language governing permissions and
 * limitations under the License.
*/

CREATE TABLE IF NOT EXISTS `ezypayment_payment_subscriptions` (
    `id` bigint unsigned NOT NULL AUTO_INCREMENT,
    `from_entity_type` varchar(120) COLLATE utf8mb4_unicode_520_ci NOT NULL,
    `from_entity_id` bigint unsigned NOT NULL,
    `to_item_type` varchar(120) COLLATE utf8mb4_unicode_520_ci,
    `to_item_id` bigint unsigned NOT NULL DEFAULT 0,
    `to_plan_id` bigint unsigned NOT NULL DEFAULT 0,
    `subscription_type` varchar(50) COLLATE utf8mb4_unicode_520_ci NOT NULL,
    `payment_product_id` bigint unsigned DEFAULT 0,
    `last_payment_order_id` bigint unsigned DEFAULT 0,
    `payment_request_order_id` bigint unsigned DEFAULT 0,
    `payment_request_count` bigint unsigned DEFAULT 0,
    `currency_id` bigint unsigned DEFAULT 0,
    `period_unit` varchar(50) COLLATE utf8mb4_unicode_520_ci,
    `period_value` bigint DEFAULT 0,
    `trial_period_unit` varchar(50) COLLATE utf8mb4_unicode_520_ci,
    `trial_period_value` bigint DEFAULT 0,
    `auto_renew` varchar(50) COLLATE utf8mb4_unicode_520_ci NOT NULL,
    `creator_admin_id` bigint unsigned NOT NULL DEFAULT 0,
    `creator_user_id` bigint unsigned NOT NULL DEFAULT 0,
    `status` varchar(50) COLLATE utf8mb4_unicode_520_ci NOT NULL,
    `created_at` datetime NOT NULL,
    `updated_at` datetime NOT NULL,
    `started_at` datetime,
    `last_renewed_at` datetime,
    `old_expiry_at` datetime,
    `expiry_at` datetime,
    `canceled_at` datetime,
    `last_payment_notification_time` datetime,
    `next_payment_notification_time` datetime,
    PRIMARY KEY (`id`),
    INDEX `index_subscription_type` (`subscription_type`),
    INDEX `index_payment_product_id` (`payment_product_id`),
    INDEX `index_last_payment_order_id` (`last_payment_order_id`),
    INDEX `index_payment_request_order_id` (`payment_request_order_id`),
    INDEX `index_period_unit` (`period_unit`),
    INDEX `index_status` (`status`),
    INDEX `index_status_expiry_time_pagination` (`status`, `expiry_at`, `payment_request_count`, `next_payment_notification_time`, `id`),
    INDEX `index_to_plan_id_creator_user_id_id` (`to_plan_id`, `creator_user_id`, `id`),
    INDEX `index_creator_user_id_id` (`creator_user_id`, `id`),
    INDEX `index_creator_user_id_status_id` (`creator_user_id`, `status`, `id`),
    INDEX `index_from_entity_type_from_entity_id_id` (`from_entity_type`, `from_entity_id`, `id`),
    INDEX `index_from_entity_type_status_id` (`from_entity_type`, `status`, `id`)
) ENGINE=InnoDB AUTO_INCREMENT=1 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_520_ci;

CREATE TABLE IF NOT EXISTS `ezypayment_payment_subscription_histories` (
    `id` bigint unsigned NOT NULL AUTO_INCREMENT,
    `payment_subscription_id` bigint unsigned NOT NULL,
    `payment_subscription_action` varchar(50) COLLATE utf8mb4_unicode_520_ci NOT NULL,
    `from_entity_type` varchar(120) COLLATE utf8mb4_unicode_520_ci NOT NULL,
    `from_entity_id` bigint unsigned NOT NULL,
    `to_item_type` varchar(120) COLLATE utf8mb4_unicode_520_ci,
    `to_item_id` bigint unsigned NOT NULL DEFAULT 0,
    `to_plan_id` bigint unsigned NOT NULL DEFAULT 0,
    `subscription_type` varchar(50) COLLATE utf8mb4_unicode_520_ci NOT NULL,
    `payment_product_id` bigint unsigned DEFAULT 0,
    `payment_order_id` bigint unsigned,
    `payment_request_order_id` bigint unsigned DEFAULT 0,
    `payment_request_count` bigint unsigned DEFAULT 0,
    `currency_id` bigint unsigned DEFAULT 0,
    `period_unit` varchar(50) COLLATE utf8mb4_unicode_520_ci,
    `period_value` bigint DEFAULT 0,
    `trial_period_unit` varchar(50) COLLATE utf8mb4_unicode_520_ci,
    `trial_period_value` bigint DEFAULT 0,
    `auto_renew` varchar(50) COLLATE utf8mb4_unicode_520_ci NOT NULL,
    `by_admin_id` bigint unsigned NOT NULL DEFAULT 0,
    `by_user_id` bigint unsigned NOT NULL DEFAULT 0,
    `status` varchar(50) COLLATE utf8mb4_unicode_520_ci NOT NULL,
    `notes` mediumtext COLLATE utf8mb4_unicode_520_ci,
    `created_at` datetime NOT NULL,
    `started_at` datetime,
    `renewed_at` datetime,
    `old_expiry_at` datetime,
    `expiry_at` datetime,
    `canceled_at` datetime,
    `last_payment_notification_time` datetime,
    `next_payment_notification_time` datetime,
    PRIMARY KEY (`id`),
    INDEX `index_payment_subscription_id` (`payment_subscription_id`)
) ENGINE=InnoDB AUTO_INCREMENT=1 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_520_ci;

CREATE TABLE IF NOT EXISTS `ezypayment_payment_plans` (
    `id` bigint unsigned NOT NULL AUTO_INCREMENT,
    `item_type` varchar(120) COLLATE utf8mb4_unicode_520_ci,
    `item_id` bigint unsigned NOT NULL DEFAULT 0,
    `plan_type` varchar(50) COLLATE utf8mb4_unicode_520_ci,
    `category_name` varchar(120) COLLATE utf8mb4_unicode_520_ci,
    `subscription_type` varchar(50) COLLATE utf8mb4_unicode_520_ci,
    `payment_product_id` bigint unsigned DEFAULT 0,
    `period_unit` varchar(50) COLLATE utf8mb4_unicode_520_ci,
    `period_value` bigint DEFAULT 0,
    `trial_period_unit` varchar(50) COLLATE utf8mb4_unicode_520_ci,
    `trial_period_value` bigint DEFAULT 0,
    `auto_renew` varchar(50) COLLATE utf8mb4_unicode_520_ci,
    `creator_admin_id` bigint unsigned NOT NULL DEFAULT 0,
    `creator_user_id` bigint unsigned NOT NULL DEFAULT 0,
    `display_order` bigint unsigned NOT NULL DEFAULT 0,
    `status` varchar(50) COLLATE utf8mb4_unicode_520_ci NOT NULL,
    `created_at` datetime NOT NULL,
    `updated_at` datetime NOT NULL,
    PRIMARY KEY (`id`),
    INDEX `index_item_type` (`item_type`),
    INDEX `index_plan_type` (`plan_type`),
    INDEX `index_category_name` (`category_name`),
    INDEX `index_subscription_type` (`subscription_type`),
    INDEX `index_period_unit` (`period_unit`),
    INDEX `index_status` (`status`),
    INDEX `index_item_pagination` (`item_type`, `item_id`, `plan_type`, `category_name`, `subscription_type`, `period_unit`, `trial_period_unit`, `auto_renew`, `creator_admin_id`, `creator_user_id`, `status`, `display_order`, `id`),
    INDEX `index_plan_type_pagination` (`plan_type`, `category_name`, `subscription_type`, `period_unit`, `trial_period_unit`, `auto_renew`, `creator_admin_id`, `creator_user_id`, `status`, `display_order`, `id`),
    INDEX `index_category_name_pagination` (`category_name`, `subscription_type`, `period_unit`, `trial_period_unit`, `auto_renew`, `creator_admin_id`, `creator_user_id`, `status`, `display_order`, `id`),
    INDEX `index_payment_product_id` (`payment_product_id`)
) ENGINE=InnoDB AUTO_INCREMENT=1 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_520_ci;

CREATE TABLE IF NOT EXISTS `ezypayment_payment_plan_histories` (
    `id` bigint unsigned NOT NULL AUTO_INCREMENT,
    `plan_id` bigint unsigned NOT NULL,
    `item_type` varchar(120) COLLATE utf8mb4_unicode_520_ci,
    `item_id` bigint unsigned NOT NULL DEFAULT 0,
    `plan_type` varchar(50) COLLATE utf8mb4_unicode_520_ci,
    `category_name` varchar(120) COLLATE utf8mb4_unicode_520_ci,
    `subscription_type` varchar(50) COLLATE utf8mb4_unicode_520_ci,
    `payment_product_id` bigint unsigned DEFAULT 0,
    `period_unit` varchar(50) COLLATE utf8mb4_unicode_520_ci,
    `period_value` bigint DEFAULT 0,
    `trial_period_unit` varchar(50) COLLATE utf8mb4_unicode_520_ci,
    `trial_period_value` bigint DEFAULT 0,
    `auto_renew` varchar(50) COLLATE utf8mb4_unicode_520_ci,
    `display_order` bigint unsigned NOT NULL DEFAULT 0,
    `status` varchar(50) COLLATE utf8mb4_unicode_520_ci NOT NULL,
    `notes` mediumtext COLLATE utf8mb4_unicode_520_ci,
    `by_admin_id` bigint unsigned NOT NULL DEFAULT 0,
    `by_user_id` bigint unsigned NOT NULL DEFAULT 0,
    `created_at` datetime NOT NULL,
    PRIMARY KEY (`id`),
    INDEX `index_plan_id` (`plan_id`)
) ENGINE=InnoDB AUTO_INCREMENT=1 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_520_ci;
