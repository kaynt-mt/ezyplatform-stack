# ezysupport

Contact forms, FAQs, recruitment, and support content.

- **Marketplace version on core 1.6.1:** `0.6.3`.
- **Verified modules:** `admin-plugin`, `web-plugin`.
- **Installation:** Passed. See the environment and general limitations in the [test report](test-report.md).

## Module map

| Lane / directory | Declared package | Declared runtime dependencies |
|---|---|---|
| `admin-plugin` — `admin/plugins/ezysupport` | `org.youngmonkeys.ezysupport` | [ezyarticle](ezyarticle.md), [ezymail](ezymail.md) |
| `web-plugin` — `web/plugins/ezysupport` | `org.youngmonkeys.ezysupport` | [ezyarticle](ezyarticle.md), [ezymail](ezymail.md) |

## HTTP, UI, and resources

The paths below come from annotations in the JAR. Mount prefixes and access permissions may differ by lane; the URLs that were actually called are listed in the testing section.

**admin-plugin** — 135 method/URI combinations identified; representative sample:

| Annotation HTTP | Class |
|---|---|
| `GET /contact-methods` | `ContactMethodController` |
| `GET /contact-methods/add` | `ContactMethodController` |
| `GET /contact-methods/{id}` | `ContactMethodController` |
| `GET /contact-methods/{id}/edit` | `ContactMethodController` |
| `GET /contact-us` | `ContactUsController` |
| `GET /contact-us/{mailId}` | `ContactUsController` |
| `GET /crontab` | `CrontabController` |
| `POST /api/v1/certbot/install` | `ApiCertbotController` |
| `POST /api/v1/certbot/{domain}/ssl` | `ApiCertbotController` |
| `POST /api/v1/contact-methods/add` | `ApiContactMethodController` |
| `POST /api/v1/crontab/{target}/auto-restart-service/start` | `ApiAutoRestartEzyPlatformController` |
| `POST /api/v1/crontab/{target}/auto-restart-service/stop` | `ApiAutoRestartEzyPlatformController` |
| `POST /api/v1/domain-settings/add` | `ApiDomainSettingController` |
| `POST /api/v1/faqs/add` | `ApiFaqsController` |
| `PUT /api/v1/admin/messages` | `ApiEzySupportMessageController` |
| `PUT /api/v1/contact-methods/{id}` | `ApiContactMethodController` |
| `PUT /api/v1/contact-methods/{id}/activate` | `ApiContactMethodController` |
| `PUT /api/v1/contact-methods/{id}/deactivate` | `ApiContactMethodController` |

**web-plugin** — 23 method/URI combinations identified; representative sample:

| Annotation HTTP | Class |
|---|---|
| `GET /about-us` | `SupportController` |
| `GET /contact-us` | `SupportController` |
| `GET /cookie-policy` | `SupportController` |
| `GET /faq` | `SupportController` |
| `GET /faqs` | `SupportController` |
| `GET /license` | `SupportController` |
| `GET /privacy-policy` | `SupportController` |
| `GET /purchase-guide` | `SupportController` |
| `GET /recruitment` | `RecruitmentController` |
| `GET /recruitment/{id}` | `RecruitmentController` |
| `GET /recruitment/{id}/apply` | `RecruitmentController` |
| `GET /terms-of-service` | `SupportController` |
| `GET /api/v1/captcha/challenge` | `ApiCaptchaController` |
| `GET /api/v1/captcha/settings` | `ApiCaptchaController` |
| `GET /api/v1/faqs` | `ApiFaqController` |
| `GET /api/v1/recruitments` | `ApiRecruitmentController` |
| `POST /api/v1/contact-us` | `ApiSupportController` |
| `POST /api/v1/recruitments/{id}/apply` | `ApiRecruitmentController` |

- **admin-plugin – Menus (final keys and paths in menus.properties):** `ezysupport: /`, `contact_us: /contact-us`, `contact_us_details: ~/contact-us/{mailId}`, `recruitment: /recruitment`, `recruitment_add: ~/recruitment/add`, `recruitment_details: ~/recruitment/{id}` (+36).

- **admin-plugin – Template:** `ezysupport/contact-method/add.html`, `ezysupport/contact-method/details.html`, `ezysupport/contact-method/edit.html`, `ezysupport/contact-method/list.html`, `ezysupport/contact-method/scripts.html`, `ezysupport/contact-us/details.html`, `ezysupport/contact-us/list.html` (+50).

- **admin-plugin – Static resources:** `ezysupport/css/style.css`, `ezysupport/html/help.html`, `ezysupport/html/help_vi.html`, `ezysupport/js/post-settings.js`.

- **web-plugin – Template:** `ezysupport/about-us.html`, `ezysupport/contact-us.html`, `ezysupport/cookie-policy.html`, `ezysupport/faq.html`, `ezysupport/license.html`, `ezysupport/privacy-policy.html`, `ezysupport/purchase-guide.html` (+5).

- **web-plugin – Static resources:** `ezysupport/css/style.css`, `ezysupport/images/icon-facebook.svg`, `ezysupport/images/icon-linkedin.svg`, `ezysupport/images/icon-x.svg` (+4).

## Data and migrations

- **Table in the DDL package (3):** `ezysupport_contact_methods`, `ezysupport_domain_settings`, `ezysupport_social_networks`.
- **Class with JPA Entity/MappedSuperclass (3):** `ContactMethod`, `DomainSetting`, `SocialNetwork`.
- **SQL admin-plugin (8 files):** `resources/scripts/scripts.sql`, `resources/scripts/contact-methods.sql`, `resources/scripts/domain-setting.sql`, `resources/scripts/alter-remove-status.sql`, `resources/scripts/alter-social-networks-1.sql`, `resources/scripts/alter-social-networks.sql`, `resources/scripts/alter-tables-1.sql` (+1).

## JARs, configuration, and extension points

### admin-plugin

- **JARs inspected:** `ezysupport-admin-plugin-0.6.3.jar`, `ezysupport-sdk-0.6.3.jar`; 261 top-level classes after deduplicating by package and class name within the lane. The SDK can appear in multiple lanes.
- **Notable packages:** `org.youngmonkeys.ezysupport.admin.appender`, `org.youngmonkeys.ezysupport.admin.config`, `org.youngmonkeys.ezysupport.admin.constant` (+30).
- **Controllers, services, and repositories (sample):** `AdminAutoRestartEzyPlatformService`, `AdminCaptchaControllerService`, `AdminCertbotService`, `AdminCertbotValidator`, `AdminConfigurationValidator`, `AdminContactMethodControllerService`, `AdminContactMethodRepository`, `AdminContactMethodService`, `AdminContactMethodValidator`.
- **Configuration and permission classes (sample):** `AdminEzySupportConfig`, `AdminEzySupportMailConfig`, `AdminEzySupportNginxConfig`, `AdminEzySupportViewMetadataConfig`, `AdminPageFragmentConfig`, `DomainSetting`, `PageFragmentConfig`.
- **Potential extension points based on class names:** `AdminDomainSettingEventHandler`.

### web-plugin

- **JARs inspected:** `ezysupport-sdk-0.6.3.jar`, `ezysupport-web-plugin-0.6.3.jar`; 162 top-level classes after deduplicating by package and class name within the lane. The SDK can appear in multiple lanes.
- **Notable packages:** `org.youngmonkeys.ezysupport.config`, `org.youngmonkeys.ezysupport.constant`, `org.youngmonkeys.ezysupport.controller.service` (+29).
- **Controllers, services, and repositories (sample):** `ApiCaptchaController`, `ApiEzySupportMessageController`, `ApiFaqController`, `ApiManagementUriController`, `ApiRecruitmentController`, `ApiServiceInformationController`, `ApiSupportController`, `CaptchaService`, `ContactMethodRepository`.
- **Configuration and permission classes (sample):** `DomainSetting`, `PageFragmentConfig`, `WebPageFragmentConfig`.
- **Potential extension points based on class names:** `WebCaptchaInterceptor`.

Classes and resources show that extension points are packaged; they do not establish API stability or confirm that every handler path has run.

## Sandbox observations

EzySupport 0.6.3 was statically inspected from its 1.6.1 Marketplace ZIP. The route observations below were recorded in the 1.5.9 sandbox run and carry forward: Admin `/ezysupport/contact-us` and Web `/contact-us` and `/faq` returned 200. No requests were sent externally.

## Integration notes

`ApiContactUsController` separates marking or unmarking spam from reading and deleting submissions, illustrating how to manage their lifecycle.

[Back to the plugin index](README.md)
