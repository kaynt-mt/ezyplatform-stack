# Guildmas Naughty-or-Nice Report
Generated: 2026-12-10 10:12:55 (manual verification scan)

## Naughty List (needs attention)
| File | Line | Marker | Text |
|------|------|--------|------|
| docs\plugins\ezyarticle.md | 203 | HACK | - **`ezyarticle_post_meta`** (6) â€” `post_id` (MUL) + `meta_key` (MUL) with a * |
| docs\research\booking-domain-deep-design.md | 35 | HACK | - `category` â€” grouping for display; categories list alphabetically (hack: Acu |
| docs\remote-development-maintainer-skill.md | 156 | HACK | guidance (build plugins properly; don't hack installed artifacts) but the skill  |
| target\mp-doc-page.html | 1661 | FIXME | fixMermaidDiagramContainerHeight($wrapper.find('.mermaid-diagram-container'), $s |
| target\mp-doc-page.html | 1705 | FIXME | function fixMermaidDiagramContainerHeight($diagramContainer, $svg) { |
| target\mp-doc-sepay.html | 1572 | FIXME | fixMermaidDiagramContainerHeight($wrapper.find('.mermaid-diagram-container'), $s |
| target\mp-doc-sepay.html | 1616 | FIXME | function fixMermaidDiagramContainerHeight($diagramContainer, $svg) { |
| target\mp-item-ezypayment.html | 2652 | FIXME | fixMermaidDiagramContainerHeight($wrapper.find('.mermaid-diagram-container'), $s |
| target\mp-item-ezypayment.html | 2696 | FIXME | function fixMermaidDiagramContainerHeight($diagramContainer, $svg) { |

## Nice List (good intentions)
| File | Line | Marker | Text |
|------|------|--------|------|
| docs\plugins\official\ezymail\12-huong-dan-cau-hinh-mailgun.md | 89 | XXX | Copy key dáº¡ng: "key-xxxxxxxxxxxxxxxxxxxx" |
| docs\plugins\official\ezypayment\06-tich-hop-payfs.md | 173 | XXX | - API Key: pk_xxxxxxxxx |
| docs\plugins\official\ezypayment\06-tich-hop-payfs.md | 174 | XXX | - Secret: whsec_xxxxxxxx |
| docs\plugins\official\ezysupport\02-huong-dan-tich-hop-cookie-consent-khi-su-dung-dich-vu-ben-thu-ba.md | 62 | XXX | KhÃ´ng dÃ¡n trá»±c tiáº¿p Ä‘oáº¡n mÃ£ `gtag.js` mÃ  Google cung cáº¥p. HÃ£y cháº |
| docs\plugins\official\ezysupport\02-huong-dan-tich-hop-cookie-consent-khi-su-dung-dich-vu-ben-thu-ba.md | 69 | XXX | data-src="https://www.googletagmanager.com/gtag/js?id=G-XXXXXXXXXX"> |
| docs\plugins\official\ezysupport\02-huong-dan-tich-hop-cookie-consent-khi-su-dung-dich-vu-ben-thu-ba.md | 76 | XXX | gtag('config', 'G-XXXXXXXXXX'); |
| docs\plugins\official\ezysupport\13-huong-dan-tich-hop-google-analytics-va-facebook-pixel.md | 37 | XXX | <script async src="https://www.googletagmanager.com/gtag/js?id=G-XXXXXXX"></scri |
| docs\plugins\official\ezysupport\13-huong-dan-tich-hop-google-analytics-va-facebook-pixel.md | 42 | XXX | gtag('config', 'G-XXXXXXX'); |
| docs\plugins\official\ezysupport\13-huong-dan-tich-hop-google-analytics-va-facebook-pixel.md | 46 | XXX | Trong Ä‘oáº¡n mÃ£ tháº­t mÃ  Google cung cáº¥p, `G-XXXXXXX` lÃ  mÃ£ Ä‘o lÆ°á»ng |
| docs\plugins\official\graphql\16-huong-dan-su-dung-mcp-tool-de-tao-graphql-fetcher-cho-admin-thong-qua-bai-viet.md | 202 | XXX | - DÃ¹ng adminXxx bean, khÃ´ng dÃ¹ng webXxx bean. |
| docs\plugins\file-manager.md | 195 | TODO | 1. **`downloadAllowed=false` is bypassable via `/view` â€” CONFIRMED GAP.** `vie |
| docs\plugins\graphql.md | 255 | XXX | into the bytecode** (builder patterns, `PostModel$PostModelBuilder` `$`-separato |
| docs\plugins\graphql.md | 256 | XXX | visibility-filtered vs adminâ†’`adminXxx` full-access). An LLM agent can introsp |
| docs\plugins\mail-server.md | 79 | XXX | - **Service duplication per lane:** `AdminMailServerXxxService`/`SocketMailServe |
| docs\plugins\mail-server.md | 80 | XXX | `WebMailServerXxxService` re-implement the same SDK interfaces in each lane (lan |
| docs\plugins\task.md | 18 | TODO | | Auto-created default columns | âœ… | prior artifact-scan verified 5 columns (` |
| docs\plugins\task.md | 157 | TODO | - **`task_issues`** (24) â€” the center of the model. `project_id` (MUL) + `issu |
| docs\research\youngmonkeys\index.md | 168 | XXX | | [Test Utilities Assertion](https://youngmonkeys.org/test-utilities/guides/test |
| docs\skills\ezyplatform-publish-skill.md | 65 | XXX | `your_â€¦`, `changeme`, `xxx`, `example` don't false-positive. |
| docs\open-questions.md | 51 | TODO | | 75 | file-manager `downloadAllowed=false` â€” is the `/view` bypass intentiona |
| examples\stack-reference\AGENTS.md | 185 | XXX | - Prefix every key with its group (`shop.`, `blog.`...) and declare the English  |
| examples\stack-reference\SKILL.md | 509 | XXX | 2. Models (`XxxModel`, `SaveXxxModel`), converters (entity <-> model) in sdk. |
| scripts\install-plugins.py | 274 | XXX | """temp=$(mktemp "$1.XXXXXX") |
| scripts\install-plugins.py | 428 | XXX | """temp=$(mktemp "$1.XXXXXX") |
| skills\upstream\ezyplatform-landing-page\scripts\ezylanding.py | 756 | TODO | todo = [] |
| skills\upstream\ezyplatform-landing-page\scripts\ezylanding.py | 776 | TODO | todo.append(name) |
| skills\upstream\ezyplatform-landing-page\scripts\ezylanding.py | 777 | TODO | out('TODO', ','.join(todo) or 'none') |
| skills\upstream\ezyplatform-landing-page\SKILL.md | 33 | TODO | | `plugins [--theme freestyle] [--lead] [--shop [--delivery]] [names...]` | stat |
| skills\upstream\ezyplatform-landing-page\SKILL.md | 89 | TODO | - For each item in `TODO`, tell the user what it is for and that the site restar |
| skills\upstream\ezyplatform-vps\scripts\ezyvps_remote.py | 1121 | TODO | todo = [] |
| skills\upstream\ezyplatform-vps\scripts\ezyvps_remote.py | 1134 | TODO | todo.append(name) |
| skills\upstream\ezyplatform-vps\scripts\ezyvps_remote.py | 1135 | TODO | out('TODO', ','.join(todo) or 'none') |
| skills\upstream\ezyplatform-vps\SKILL.md | 124 | TODO | - `backup --label before-plugins`, then `plugins freestyle ezyarticle ezylogin e |
| target\mp-doc-page.html | 1890 | TODO | resolve(toDocumentMarkdown(data)); |
| target\mp-doc-page.html | 1900 | TODO | function toDocumentMarkdown(data) { |
| target\mp-doc-sepay.html | 1801 | TODO | resolve(toDocumentMarkdown(data)); |
| target\mp-doc-sepay.html | 1811 | TODO | function toDocumentMarkdown(data) { |
| target\open-questions.backup.md | 100 | TODO | | 75 | file-manager `downloadAllowed=false` â€” is the `/view` bypass intentiona |
| target\open-questions.backup2.md | 51 | TODO | | 75 | file-manager `downloadAllowed=false` â€” is the `/view` bypass intentiona |

## Summary
- Naughty points: 18
- Nice points: 39
- Verdict: Nice

*This is a manual verification scan. The automation-generated report will be similar.*
