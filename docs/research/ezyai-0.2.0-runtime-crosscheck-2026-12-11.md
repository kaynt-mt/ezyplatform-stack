# Ezyai 0.2.0 runtime cross-check — 2026-12-11

Status: **DONE_WITH_CONCERNS PARENT-ONLY**. Evidence is exact-artifact-matched sandbox runtime probing with fake local OpenAI-compatible capture servers and benign fixture posts/products/users. **No independent lane evidence exists** because child sessions were quota-blocked. No real provider key, real PII, external AI call, destructive production action or exploit payload was used. Matrix: [ezyai-0.2.0-runtime-matrix-2026-12-11.json](ezyai-0.2.0-runtime-matrix-2026-12-11.json).

## Runtime identity and fixture boundary

- The exact marketplace zip was manually installed/activated in the disposable sandbox; admin/web/socket plugin activation caches showed ezyai and dependencies.
- Fake provider listeners were bound locally on the host and reached from the container through the docker gateway. They captured request bodies/authorization headers and returned controlled OpenAI-shaped responses.
- A fixture CHATGPT profile used model `fake-model`, datasource `DEFAULT`, status `ACTIVATED` and a fake key. One AI_SKILL post allowed only `search_knowledge_data_list`; the fake provider deliberately emitted `search_knowledge_data_by_type_and_id` as a negative control.
- A fixture user and bot channel exercised real ezychat web streaming. Socket probes used the same sandbox socket service manually enabled/started, then stopped and cleaned.
- Fixture skill posts/products/prices/orders/packages/notifications/settings/chat rows were all removed afterward. Two pre-existing residual `INTERNAL_PUBLISHED` skill posts (`Compose Email`, `Create Mail Template`, author id 0) were preserved because provenance is unresolved; they are documented, not treated as current fixtures.

## Positive controls that passed

1. **Artifact/route mounting was real.** Admin JSON required the plugin-prefixed `/ezyai/api/v1`; `/api/v1` on admin returned the HTML catch-all with HTTP 200. Web ezyai API was root-mounted `/api/v1`; `/ezyai/api/v1` on web was HTML catch-all.
2. **Fake-provider chat works end-to-end through ezychat.** A plaintext non-E2EE user channel message produced SSE user/bot events. The final bot JSON content was `final-after-tool` with knowledge metadata after the tool round trip.
3. **Server-controlled context reaches tools.** The search handler received the default datasource/context and returned structured post data. The final model-facing stream included metadata pointing at the fetched public post.
4. **Slug knowledge lookup works.** A provider tool call using the real slug returned the expected published post content.
5. **Seller ownership hiding works.** A second seller/user probing another seller's skill received 404-shaped not-found behavior rather than a useful object-existence oracle.
6. **Purchase locking and unlocking are exact in the controlled path.** After a positive price, anonymous and author package downloads returned 403 `{"skill":"notPurchased"}`. A controlled PAID ecommerce order for the buyer unlocked the package for that buyer only.
7. **Admin download tokens are signed and bound.** A valid admin-minted token downloaded the package despite purchase locking; tampered/expired-shape/wrong-skill tokens returned invalid-token 403 behavior. The design intentionally bypasses purchase.
8. **Zip negative controls are strong.** Traversal paths, `..` segments, case-duplicate paths, empty zips and oversized cumulative content were rejected. A valid package was rewritten/normalized in memory; the stored zip had fixed `1980-01-01` timestamps and no extraction directory appeared.
9. **Revision workflow moves the correct package/content.** Seller package creation entered `REQUEST_APPROVAL`; replacement created a revision; approval moved v2 package/content to the public skill and deleted the revision row/file.
10. **Socket positive/negative auth controls work.** Invalid user token login was rejected. Valid admin/user logins entered the chat zone and could see ezyai plugin info. The socket service was stopped afterward.

## Runtime-confirmed defects and hazards

### A. Stock admin AI test console is broken

`POST /ezyai/api/v1/ai-chat-services/CHATGPT/chat/stream` returned HTTP 200 at the transport layer but produced no useful answer. Logs show `NullPointerException` in `AdminEzyAIModelToResponseConverter.toErrorChatResponse` after the request path failed. Exact artifact root cause: the request contains `profileName`, but the converter never resolves it into a `ChatProfileModel`; both provider request creation and error serialization dereference `request.getProfile()` null. This is a stock feature regression, not merely missing provider configuration, because the same fake profile worked through the real ezychat lane.

### B. Tool allowlisting is advisory to the model, not enforced at execution

The first fake-provider request advertised only `search_knowledge_data_list`, matching the skill metadata. The provider then emitted a call to `search_knowledge_data_by_type_and_id`. Runtime executed it and the second provider request contained a tool message with the fetched content. Therefore per-skill `allowed-tool-names` constrains what the model is told about, not what the server executes if the model/provider emits another registered tool name.

Impact is amplified because socket/ezyai aggregates cross-plugin MCP tool handlers. Any tool exposed in the runtime tool registry can become callable through a malicious/confused/provider-compromised model response if its exact name is known or guessed. Server-side context keys cannot be overridden by the model because context is merged after model arguments; that positive control does not restore the missing tool-name allowlist.

### C. Detail knowledge lookup bypasses the configured post-type boundary

A published fixture `PAGE` outside the default knowledge post types was returned through detail lookup and sent back to the fake provider. List search respects configured post types, but detail fetch checks only `PUBLISHED`. This proves the allowlist is a discovery filter, not a confidentiality boundary for published ezyarticle content.

A second runtime-confirmed defect: detail lookup by slug worked, while numeric string code `5` returned `Error: knowledge data not found`. Artifact explains exactly that the fallback parses `postId` but mistakenly calls `findById(id)` again rather than `findById(postId)`.

### D. Masked-key endpoint update redirects a preserved credential

A profile update with `apiKey` masked as all `*` and a changed endpoint succeeded. The next provider request arrived at the second fake endpoint with `Authorization: Bearer fake-runtime-key-not-real`. This proves the exact credential-custody hazard: an operator who cannot read the stored key can preserve it while redirecting it to an arbitrary endpoint. Endpoint input had no scheme/host/private-IP validation. The fake key was deliberately non-real; no real secret was used.

### E. Settings update is fragile and numerically under-validated

- `{}` was rejected cleanly because primitive package sizes become zero and package-size validation fails before writes.
- A request with valid package sizes but omitted nullable collection/string fields caused HTTP 500 `NullPointerException` in `setArrayValue(null)`; no writes occurred in that probe because failure happened at the first setter.
- Once a complete object was supplied, zero/negative values for knowledge limits/chunk sizes/max tool interactions persisted because only package sizes/download-expiry are range-validated.
- With `maxAllowedToolInteractions=-1`, the tool loop did not execute and the service moved directly to final streaming. This is useful evidence of behavior, but also shows a dangerous operability footgun: invalid numeric values can silently disable retrieval/tool behavior rather than being rejected.

### F. Paid package preview is public even when download is locked

For a priced package, `/api/v1/skill-library/skills/{id}/files` remained publicly accessible and returned limited first-line text preview while `/package` and `/download` correctly returned 403. Script/binary previews are suppressed. This appears deliberate as a catalog preview, but it is an information-disclosure boundary operators must understand: “paid” does not mean all package content/metadata is private.

### G. Rich HTML descriptions can become public active HTML

A direct admin-published HTML description containing an event handler rendered raw inside the public detail page as active HTML. A markdown description remained visible as escaped markdown text (not converted to formatted HTML), so this is not a universal markdown XSS. The dangerous boundary is specifically rich non-TEXT `descriptionHtml` rendered through `th:utext`. Seller-created unsafe descriptions enter review/pending, but admin direct publish or approval can still publish active HTML; warnings are non-blocking.

### H. Public non-content fields can change while content/package review is pending

Seller edits to a published skill could update public title/summary/product fields immediately even when package/content replacement required approval. This is intended according to the controller comment (“only content changes … are reviewed”) but operationally important: moderation is not a full object freeze.

### I. Socket MCP surface is cross-zone and admin-only but broader than ezyai

In the chat zone, ezyai plugin info was visible to admin/user sessions but `mcpToolList` did not respond. In the admin zone, socket-monitor plugin id 7 exposed `mcpToolList` to an admin socket session and returned cross-plugin tools including ecommerce `create_product_checkout_link`, `fetch_product_price`, `ping`, and ezyai knowledge search/detail tools. A user token could not enter the admin zone. This confirms the artifact architecture and shows why tool execution must be server-side least-privilege: the aggregated catalog is cross-plugin even when invoked through ezyai chatbot machinery.

## Artifact-decisive but not runtime-reproduced

- seller-selected currency ignored because web save passes `0` rather than request `currencyId` (artifact exact);
- script files accepted with no malware scan/signing/provenance analysis (artifact exact; only preview suppression verified);
- trash leaving package file/meta behind (artifact exact);
- undeclared ecommerce/ezyarticle dependency failure when those plugins are absent (not safe to uninstall in the shared sandbox);
- real provider compatibility/rate-limit behavior;
- refund/cancellation lifecycle beyond the exact PAID-order query;
- browser execution of active HTML beyond rendered raw markup evidence.

## Cleanup verification

Post-probe cleanup verified zero fixture-owned rows for posts 26–34, post meta/history/terms, skill products/prices/orders, chat channel/messages/members/webhook/profile/meta, ezyai settings, default profile setting, generated user/tokens, seller role/shop rows and approval letters/notifications. Package files 29/30/33/34 were absent, fake providers were killed, socket was stopped, `.runtime/socket/info.txt` was removed, and no socket pid file remained. The pre-existing fixture victim password field was restored exactly from its backup. Residual posts 11/12 remained intentionally because they predate current fixtures and their provenance is unresolved.
