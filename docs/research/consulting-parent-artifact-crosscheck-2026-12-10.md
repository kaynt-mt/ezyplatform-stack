# Consulting 0.1.7 parent artifact cross-check — 2026-12-10

Status: `PARENT-ONLY`; independent lanes were unavailable (`out_of_quota`). This document records the raw artifact facts used by the deep dive.

## Artifact hashes

- `consulting-0.1.6.zip` sha256 `99f017795c4062981466135322b86178df6316a89be490e74fd982053ad2b8a5`, size 1,084,459
- `consulting-0.1.7.zip` sha256 `d7a1d83720405572b6621e378334c9eec64f466a1986df28cb6ff7ca84c61e82`, size 1,084,475

## Release diff

- zero class-bytecode differences across admin/plugin/theme jar pairs;
- zero SQL files;
- one behaviorally relevant template diff: language selection now uses `data-web-language-code` and `this.dataset.webLanguageCode` instead of interpolating the language code into an inline `onclick` string;
- metadata/version/dependency files changed.

## Decisive bytecode facts

- `POST /api/v1/services/{id}/consultation/register` is not annotated `@Authenticated`; `userId` is optional injection.
- `GET /api/v1/consultations/history` binds `contactEmail` and `contactPhoneNumber` via `@RequestCookie`.
- `GET /customers/{identifier}/consultations/history` has no authentication annotation and sets a seven-day plaintext `contactEmail` or `contactPhoneNumber` cookie when identifier parsing succeeds.
- Consulting calls `WebContactUsService.addContactUsMessage` directly, not `WebContactUsControllerService`; the ezysupport spam-check wrapper is bypassed.
- Registration HTML is built by raw string concatenation with enterprise name, service title/link and description.
- `serviceInformationContentFormat` selects `article` vs `step-by-step`; step mode splits raw content lines.
- Document list filtering uses `document` category + `PUBLISHED`; document detail calls generic `getProductDetailsByCode` without a category constraint.
- `AdminDocumentProductConfig` creates shared ecommerce category `document`; `AdminConsultingPostConfig` creates default Zalo/Phone contact methods.
- `AdminBranchController` can create a default activated shop during an authenticated GET when no default shop exists.
- `SERVICE` posts, not ecommerce products, back the service catalog; `document`-category ecommerce products back the document library.

## Output/template facts

- numerous intentional `th:utext` sinks render CMS-controlled rich content;
- AJAX renderers concatenate service title/summary/icon class, history title/slug, FAQ question and document fields into `.html()`/`.append()`;
- `${emailOrPhone}` is a JavaScript template literal, not a broken Thymeleaf marker.
