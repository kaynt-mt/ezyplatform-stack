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

ALTER TABLE `ezypayment_payment_subscriptions`
ADD INDEX `index_to_plan_id_creator_user_id_id` (`to_plan_id`, `creator_user_id`, `id`);

ALTER TABLE `ezypayment_payment_subscriptions`
ADD INDEX `index_creator_user_id_id` (`creator_user_id`, `id`);

ALTER TABLE `ezypayment_payment_subscriptions`
ADD INDEX `index_creator_user_id_status_id` (`creator_user_id`, `status`, `id`);

ALTER TABLE `ezypayment_payment_subscriptions`
ADD INDEX `index_from_entity_type_status_id` (`from_entity_type`, `status`, `id`);

ALTER TABLE `ezypayment_payment_plans`
ADD INDEX `index_payment_product_id` (`payment_product_id`);
