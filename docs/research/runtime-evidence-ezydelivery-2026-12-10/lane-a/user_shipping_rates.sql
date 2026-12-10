/*
 * Copyright 2025 youngmonkeys.org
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

CREATE TABLE IF NOT EXISTS `ezydelivery_user_shipping_rates` (
    `id` bigint unsigned NOT NULL AUTO_INCREMENT,
    `user_id` bigint unsigned NOT NULL,
    `currency_id` bigint unsigned NOT NULL,
    `original_shipping_rate` char(85) COLLATE utf8mb4_unicode_520_ci,
    `shipping_rate` char(85) COLLATE utf8mb4_unicode_520_ci,
    `discount_amount` char(85) COLLATE utf8mb4_unicode_520_ci,
    `discount_percent` decimal(10,2) NOT NULL DEFAULT 0,
    `updated_by_admin_id` bigint unsigned NOT NULL DEFAULT 0,
    `updated_by_user_id` bigint unsigned NOT NULL DEFAULT 0,
    `created_at` datetime NOT NULL,
    `updated_at` datetime NOT NULL,
    PRIMARY KEY (`id`),
    UNIQUE KEY `key_user_id_currency_id` (`user_id`, `currency_id`),
    INDEX `user_id` (`user_id`),
    INDEX `index_currency_id` (`currency_id`),
    INDEX `index_original_shipping_rate` (`original_shipping_rate`),
    INDEX `index_shipping_rate` (`shipping_rate`),
    INDEX `index_discount_amount` (`discount_amount`),
    INDEX `index_discount_percent` (`discount_percent`),
    INDEX `index_created_at` (`created_at`),
    INDEX `index_updated_at` (`updated_at`)
) ENGINE=InnoDB AUTO_INCREMENT=1 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_520_ci;

CREATE TABLE IF NOT EXISTS `ezydelivery_user_shipping_rate_histories` (
    `id` bigint unsigned NOT NULL AUTO_INCREMENT,
    `user_id` bigint unsigned NOT NULL,
    `currency_id` bigint unsigned NOT NULL,
    `original_shipping_rate` char(85) COLLATE utf8mb4_unicode_520_ci,
    `shipping_rate` char(85) COLLATE utf8mb4_unicode_520_ci,
    `notes` mediumtext COLLATE utf8mb4_unicode_520_ci,
    `updated_by_admin_id` bigint unsigned NOT NULL DEFAULT 0,
    `updated_by_user_id` bigint unsigned NOT NULL DEFAULT 0,
    `created_at` datetime NOT NULL,
    PRIMARY KEY (`id`),
    INDEX `user_id_currency_id` (`user_id`, `currency_id`),
    INDEX `index_created_at` (`created_at`)
) ENGINE=InnoDB AUTO_INCREMENT=1 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_520_ci;

CREATE TABLE IF NOT EXISTS `ezydelivery_delivery_order_shipping_rates` (
    `id` bigint unsigned NOT NULL AUTO_INCREMENT,
    `delivery_order_id` bigint unsigned NOT NULL,
    `currency_id` bigint unsigned NOT NULL,
    `original_shipping_rate` char(85) COLLATE utf8mb4_unicode_520_ci,
    `shipping_rate` char(85) COLLATE utf8mb4_unicode_520_ci,
    `discount_amount` char(85) COLLATE utf8mb4_unicode_520_ci,
    `discount_percent` decimal(10,2) NOT NULL DEFAULT 0,
    `updated_by_admin_id` bigint unsigned NOT NULL DEFAULT 0,
    `updated_by_user_id` bigint unsigned NOT NULL DEFAULT 0,
    `created_at` datetime NOT NULL,
    `updated_at` datetime NOT NULL,
    PRIMARY KEY (`id`),
    UNIQUE KEY `key_delivery_order_id_currency_id` (`delivery_order_id`, `currency_id`),
    INDEX `delivery_order_id` (`delivery_order_id`),
    INDEX `index_currency_id` (`currency_id`),
    INDEX `index_original_shipping_rate` (`original_shipping_rate`),
    INDEX `index_shipping_rate` (`shipping_rate`),
    INDEX `index_discount_amount` (`discount_amount`),
    INDEX `index_discount_percent` (`discount_percent`),
    INDEX `index_created_at` (`created_at`),
    INDEX `index_updated_at` (`updated_at`)
) ENGINE=InnoDB AUTO_INCREMENT=1 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_520_ci;

CREATE TABLE IF NOT EXISTS `ezydelivery_delivery_order_shipping_rate_histories` (
    `id` bigint unsigned NOT NULL AUTO_INCREMENT,
    `delivery_order_id` bigint unsigned NOT NULL,
    `currency_id` bigint unsigned NOT NULL,
    `original_shipping_rate` char(85) COLLATE utf8mb4_unicode_520_ci,
    `shipping_rate` char(85) COLLATE utf8mb4_unicode_520_ci,
    `notes` mediumtext COLLATE utf8mb4_unicode_520_ci,
    `updated_by_admin_id` bigint unsigned NOT NULL DEFAULT 0,
    `updated_by_user_id` bigint unsigned NOT NULL DEFAULT 0,
    `created_at` datetime NOT NULL,
    PRIMARY KEY (`id`),
    INDEX `user_id_delivery_order_id_currency_id` (`delivery_order_id`, `currency_id`),
    INDEX `index_created_at` (`created_at`)
) ENGINE=InnoDB AUTO_INCREMENT=1 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_520_ci;
