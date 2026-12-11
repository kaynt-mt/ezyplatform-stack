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

ALTER TABLE `ezydelivery_user_shipping_requests`
ADD COLUMN `recipient_country_name` varchar(200) COLLATE utf8mb4_unicode_520_ci AFTER `recipient_ward_id`,
ADD COLUMN `recipient_province_name` varchar(200) COLLATE utf8mb4_unicode_520_ci AFTER `recipient_country_name`,
ADD COLUMN `recipient_district_name` varchar(200) COLLATE utf8mb4_unicode_520_ci AFTER `recipient_province_name`,
ADD COLUMN `recipient_ward_name` varchar(200) COLLATE utf8mb4_unicode_520_ci AFTER `recipient_district_name`;
