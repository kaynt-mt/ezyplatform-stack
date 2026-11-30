# ezymarketing

Advertising, campaigns, and shortened links.

- **Marketplace version on core 1.6.1:** `0.3.8`.
- **Verified modules:** `admin-plugin`, `web-plugin`.
- **Installation:** Passed. See the environment and general limitations in the [test report](test-report.md).

## Module map

| Lane / directory | Declared package | Declared runtime dependencies |
|---|---|---|
| `admin-plugin` — `admin/plugins/ezymarketing` | `org.youngmonkeys.ezymarketing` | [ecommerce](ecommerce.md), [ezyarticle](ezyarticle.md), [ezymail](ezymail.md), [ezysupport](ezysupport.md) |
| `web-plugin` — `web/plugins/ezymarketing` | `org.youngmonkeys.ezymarketing` | [ecommerce](ecommerce.md), [ezyarticle](ezyarticle.md), [ezymail](ezymail.md), [ezysupport](ezysupport.md) |

## HTTP, UI, and resources

The paths below come from annotations in the JAR. Mount prefixes and access permissions may differ by lane; the URLs that were actually called are listed in the testing section.

**admin-plugin** — 116 method/URI combinations identified; representative sample:

| Annotation HTTP | Class |
|---|---|
| `GET /advertisements` | `AdminAdvertisementsController` |
| `GET /advertisements/add` | `AdminAdvertisementsController` |
| `GET /advertisements/{id}` | `AdminAdvertisementsController` |
| `GET /advertisements/{id}/edit` | `AdminAdvertisementsController` |
| `GET /campaigns` | `AdminMarketingCampaignsController` |
| `GET /campaigns/add` | `AdminMarketingCampaignsController` |
| `GET /campaigns/{campaignId}/participant-segments/add` | `AdminMarketingCampaignParticipantSegmentsController` |
| `POST /api/v1/advertisements/add` | `AdminApiAdvertisementController` |
| `POST /api/v1/campaign-participant-segments/add` | `AdminApiMarketingCampaignParticipantSegmentController` |
| `POST /api/v1/campaigns/add` | `AdminApiMarketingCampaignController` |
| `POST /api/v1/campaigns/add-from-mail-template` | `AdminApiMarketingCampaignController` |
| `POST /api/v1/follow-up-workflows/add` | `AdminApiMarketingFollowUpWorkflowController` |
| `POST /api/v1/participant-segments/add` | `AdminApiMarketingParticipantSegmentController` |
| `POST /api/v1/shorted-urls/add` | `AdminApiShortedUrlController` |
| `PUT /api/v1/advertisements/{advertisementId}/cost-rates` | `AdminApiAdvertisementCostController` |
| `PUT /api/v1/advertisements/{advertisementId}/costs` | `AdminApiAdvertisementCostController` |
| `PUT /api/v1/advertisements/{advertisementId}/platform-statistics` | `AdminApiAdvertisementPlatformStatisticController` |
| `PUT /api/v1/advertisements/{id}` | `AdminApiAdvertisementController` |

**web-plugin** — 8 method/URI combinations identified; representative sample:

| Annotation HTTP | Class |
|---|---|
| `GET /` | `WebShortedUrlController` |
| `GET /advertisements/{id}/click` | `WebAdvertisementController` |
| `GET /ezymarketing/advertisements/embed` | `WebAdvertisementController` |
| `GET /ezymarketing/api/v1/advertisements` | `WebApiAdvertisementController` |
| `GET /ezymarketing/api/v1/advertisements/popup` | `WebApiAdvertisementController` |
| `GET /ezymarketing/api/v1/advertisements/positions/{position}` | `WebApiAdvertisementController` |
| `GET /ezymarketing/api/v1/advertisements/settings` | `WebApiAdvertisementController` |
| `POST /ezymarketing/api/v1/conversion-events/add` | `WebApiMarketingConversionEventController` |

- **admin-plugin – Menus (final keys and paths in menus.properties):** `ezymarketing: /`, `advertisements: /advertisements`, `shorted_urls: /shorted-urls`, `shorted_urls_add: ~/shorted-urls/add`, `shorted_urls_edit: ~/shorted-urls/{id}/edit`, `campaigns: /campaigns` (+30).

- **admin-plugin – Template:** `ezymarketing/advertisement/add.html`, `ezymarketing/advertisement/cost.html`, `ezymarketing/advertisement/details.html`, `ezymarketing/advertisement/edit.html`, `ezymarketing/advertisement/list.html`, `ezymarketing/advertisement/platform-statistic.html`, `ezymarketing/advertisement/scripts.html` (+53).

- **admin-plugin – Static resources:** `ezymarketing/css/marketing-cost.css`, `ezymarketing/js/marketing-cost.js`.

- **web-plugin – Template:** `ezymarketing/advertisement/embed.html`, `ezymarketing/personalized-feed/index.html`, `ezymarketing/shorted-url/redirection.html`.

- **web-plugin – Static resources:** `ezymarketing/css/ads-layout.css`, `ezymarketing/css/ads.css`, `ezymarketing/css/style.css`, `ezymarketing/js/embed.js` (+1).

## Data and migrations

- **Table in the DDL package (19):** `ezymarketing_advertisements`, `ezymarketing_campaign_participant_segments`, `ezymarketing_campaigns`, `ezymarketing_conversion_events`, `ezymarketing_conversion_types`, `ezymarketing_cost_rates`, `ezymarketing_daily_costs`, `ezymarketing_daily_statistics`, `ezymarketing_participant_segment_participants`, `ezymarketing_participant_segments`, `ezymarketing_shorted_urls`, `ezymarketing_workflow_participant_step_logs`, `ezymarketing_workflow_participants`, `ezymarketing_workflow_run_participant_segment_participants`, `ezymarketing_workflow_runs`, `ezymarketing_workflow_statistics`, `ezymarketing_workflow_steps`, `ezymarketing_workflow_triggers`, `ezymarketing_workflows`.
- **Class with JPA Entity/MappedSuperclass (19):** `Advertisement`, `MarketingCampaign`, `MarketingCampaignParticipantSegment`, `MarketingConversionEvent`, `MarketingConversionType`, `MarketingCostRate`, `MarketingDailyCost`, `MarketingDailyStatistic`, `MarketingParticipantSegment`, `MarketingParticipantSegmentParticipant`, `MarketingWorkflow`, `MarketingWorkflowParticipant`, `MarketingWorkflowParticipantStepLog`, `MarketingWorkflowRun`, `MarketingWorkflowRunParticipantSegmentParticipant`, `MarketingWorkflowStatistic`, `MarketingWorkflowStep`, `MarketingWorkflowTrigger` (+1).
- **SQL admin-plugin (17 files):** `resources/scripts/scripts.sql`, `resources/scripts/follow-up-workflow.sql`, `resources/scripts/marketing-cost.sql`, `resources/scripts/shorted-url.sql`, `resources/scripts/workflow-run-participant-segment-participant.sql`, `resources/scripts/workflow.sql`, `resources/scripts/alter-advertisement-index.sql` (+10).

## JARs, configuration, and extension points

### admin-plugin

- **JARs inspected:** `ezymarketing-admin-plugin-0.3.8.jar`, `ezymarketing-sdk-0.3.8.jar`; 613 top-level classes after deduplicating by package and class name within the lane. The SDK can appear in multiple lanes.
- **Notable packages:** `org.youngmonkeys.ezymarketing.admin.appender`, `org.youngmonkeys.ezymarketing.admin.config`, `org.youngmonkeys.ezymarketing.admin.constant` (+34).
- **Controllers, services, and repositories (sample):** `AdminAdvertisementContractService`, `AdminAdvertisementControllerService`, `AdminAdvertisementCostValidator`, `AdminAdvertisementPlatformStatisticValidator`, `AdminAdvertisementRepository`, `AdminAdvertisementService`, `AdminAdvertisementValidator`, `AdminAdvertisementsController`, `AdminApiAdvertisementController`.
- **Configuration and permission classes (sample):** `AdminEzyMarketingConversionTypeConfig`, `AdminEzyMarketingCustomerPortraitConfig`, `AdminEzyMarketingDataAppenderConfig`, `AdminEzyMarketingParticipantFetchingScriptTemplateConfig`, `AdminEzyMarketingPostTypeConfig`, `AdminEzyMarketingViewMetadataConfig`.
- **Potential extension points based on class names:** `AddConversionEventEventHandler`, `AdminAddConversionEventEventHandler`, `AdminCreateShortedUrlEventHandler`, `AdminErpContractChargeAddedEventHandler`, `AdminErpContractStatusChangedEventHandler`, `AdminFetchErpContractChargeSourceMapEventHandler`, `AdminFetchErpContractTypesEventHandler`, `AdminJavascriptWorkflowHandler`, `AdminSendEmailToOneUserWorkflowHandler` (+4).

### web-plugin

- **JARs inspected:** `ezymarketing-sdk-0.3.8.jar`, `ezymarketing-web-plugin-0.3.8.jar`; 355 top-level classes after deduplicating by package and class name within the lane. The SDK can appear in multiple lanes.
- **Notable packages:** `org.youngmonkeys.ezymarketing.constant`, `org.youngmonkeys.ezymarketing.converter`, `org.youngmonkeys.ezymarketing.entity` (+25).
- **Controllers, services, and repositories (sample):** `AdvertisementRepository`, `AdvertisementService`, `EzyMarketingSettingService`, `MarketingCampaignParticipantSegmentRepository`, `MarketingCampaignParticipantSegmentService`, `MarketingCampaignRepository`, `MarketingCampaignService`, `MarketingConversionEventRepository`, `MarketingConversionEventService`.
- **Potential extension points based on class names:** `AddConversionEventEventHandler`, `CreateShortedUrlEventHandler`, `WebAddConversionEventEventHandler`, `WebCreateShortedUrlEventHandler`, `WebEzyMarketingExceptionHandler`, `WebPersonalizedFeedViewDecoratorEventHandler`.

Classes and resources show that extension points are packaged; they do not establish API stability or confirm that every handler path has run.

## Sandbox observations

EzyMarketing 0.3.8 was statically inspected from its 1.6.1 Marketplace ZIP. The route observations below were recorded in the 1.5.9 sandbox run and carry forward: Admin `/ezymarketing/advertisements` and Web `/ezymarketing/api/v1/advertisements` returned 200.

## Integration notes

See how links are identified and tracked. Do not add tracking codes to private URLs by default.

[Back to the plugin index](README.md)
