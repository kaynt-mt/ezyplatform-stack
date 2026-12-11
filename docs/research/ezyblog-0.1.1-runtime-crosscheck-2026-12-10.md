# Ezyblog 0.1.1 parent runtime cross-check — 2026-12-10

Status: DONE_WITH_CONCERNS; parent-only because independent runtime lane suspended for quota. Sandbox was disposable and isolated. No production system, real secret, real PII, destructive payload or external delivery was used.

## Runtime environment

- core 1.6.3
- ezyarticle 1.5.8 (the version pinned by ezyblog 0.1.1/runtime manifest)
- ezyblog theme 0.1.1 active
- comments deliberately enabled and anonymous commenting deliberately allowed only for fixture probes

## Positive controls

- `/` 200 with `<title>Home</title>`
- `/posts` 200
- published post/page fixtures render 200
- unauthenticated post/page preview routes 302 to SSO/login
- exact `MOZILLA_RHINO_JAVASCRIPT` comment did not execute in tested path
- main server-rendered post card escaped malicious-looking title

## Runtime-confirmed security matrix

| Boundary | Exact result |
|---|---|
| post HTML script | browser marker executed |
| page HTML script | browser marker executed |
| post/page `JAVASCRIPT` `40+3` | output `43` |
| post/page `THYMELEAF` arithmetic | output `43` |
| comment `JAVASCRIPT` | DB `40+3`, response `43` |
| comment `THYMELEAF` | DB template source, response `43` in fixture shape |
| comment `MOZILLA_RHINO_JAVASCRIPT` | response literal `40+3` |
| comment content DOM XSS | benign `img/onerror` executed |
| guest comment authorName DOM XSS | benign `img/onerror` executed |
| recent post title DOM XSS | benign `img/onerror` executed in footer; main card escaped |
| recent comment authorName DOM XSS | benign `img/onerror` executed in footer |
| menu linkText DOM XSS | benign `img/onerror` executed |
| menu customLink javascript | accepted, persisted, rendered verbatim, executed after real click |
| footer search encoding | input `a&b=<x>` became `/search?keyword=a&b=%3Cx%3E` |
| unknown path | HTTP 200 with Not found/404 page body |

## Corrections and caveats

- Programmatic `.click()` on the `javascript:` anchor did not execute it; a real browser click did. Only real-click evidence is used.
- An initial longer JavaScript URL payload was rejected as invalid while simpler `javascript:` values were accepted. Validation is URI-syntax-dependent, not scheme protection.
- The post image event probe was malformed by quoting and is not used as evidence; the post script marker is sufficient.
- Runtime evidence does not establish independent-lane confirmation because the lane never reached probes.
