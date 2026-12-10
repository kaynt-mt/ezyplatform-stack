# Consulting 0.1.7 runtime cross-check — 2026-12-10

Status: `DONE_WITH_CONCERNS`. Parent-only runtime verification in the disposable sandbox. No independent lane evidence exists.

## Positive controls

- published `SERVICE` post `CONSULTING-SVC-20261210` appeared in `/api/v1/services`, `/services`, detail and home;
- invalid service id `999999` -> `400 {"registerServiceId":"notFound"}`; id `0` -> `400 {"registerServiceId":"required"}`;
- unauthenticated admin consulting routes redirected to `/login`;
- document-category product appeared in `/api/v1/documents` only after category linkage;
- non-document product was absent from the document list.

## Confirmed risks

- anonymous valid registration -> `204`; repeated identical registrations -> three rows;
- blank email accepted -> `204` despite HTML `required`;
- active HTML registration content stored verbatim in `ezymail_mails.mail_content`;
- phone cookie `contactPhoneNumber=0999000111` returned the matching registration without authentication;
- email-cookie/path lookup was broken/fragile (`400` raw cookie, no rows encoded);
- service title containing benign active HTML was returned verbatim by `/api/v1/services`;
- published non-document product rendered at `/documents/CONSULTING-NONDOC-20261210`;
- public not-found document responses render HTTP 200 with `<title>Not found</title>` through inherited error handling.

## Exact persistence evidence

```text
mail_type=REGISTER_CONSULTATION
status=SENT
mail_from=consulting-victim@example.com
mail_title=Register consultation of CONSULTING-SVC-20261210
metadata supportServiceId=18
metadata supportUserPhoneNumber=0999000111
```

`SENT` is local workflow state, not proof of outbound supporter delivery.

## Not tested

- real SMTP/supporter notification delivery and response-mail rendering;
- authenticated ordinary-user registration composer linkage;
- Zalo/OA task-list integration with a real customer/task provider;
- browser-executed DOM XSS recording;
- multi-language behavior beyond artifact inspection.
