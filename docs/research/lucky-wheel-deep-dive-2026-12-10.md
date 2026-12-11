# Lucky Wheel 0.0.1 deep dive — artifact + runtime evidence

**Date:** 2026-12-10
**Artifact:** `lucky-wheel-0.0.1.zip` sha256 `de60d9716ce324ef933fa288e529357958f1f8cf270ecb984782705c11817c20`, size `6,072,781` bytes, 56 zip entries
**Runtime:** disposable sandbox, core 1.6.3, all five lanes installed/activated by the marketplace installer; socket lane started manually inside the disposable container
**Status:** `DONE_WITH_CONCERNS`
**Cross-check status:** parent-only. Both independent lane creations failed with `out_of_quota`; **no independent lane evidence exists**. Decisive claims below are direct artifact bytecode/resource inspection plus isolated-runtime probes performed by the parent.

## Verdict

Lucky Wheel is a 2023 demonstration of the five-module packaging pattern, not a production-ready promotion engine. It has no database tables, no spin audit, no prize fulfillment, no account/wallet/points integration, no per-user spin budget and no admin configuration. Its entire game state is one mutable in-memory copy of `wheel.json`; restart resets it.

The deep dive materially corrects the older corpus:

1. **Every non-empty win decrements stock twice.** `WheelService.spin()` decrements the selected non-empty fragment inside its lock, then `RequestController.spin()` calls `decreaseQuantity(result)` again. A controlled runtime wheel with `quantity=2` and forced ratio `100` produced exactly one KEY result followed by EMPTY results. If quantity were consumed once, two KEY results were expected. Effective stock is approximately half the configured quantity.
2. **Startup requires the socket-plugin resource directory, not just jar wildcards.** `wheel.json` is outside the jar. Java classpath wildcards such as `resources/*` do not expose non-jar files as classpath resources. Without `socket/plugins/lucky-wheel/resources` exactly on the socket classpath, the app still starts but `WheelService` and `RequestController` are silently skipped because `wheel.json` cannot be loaded.
3. **The app id is dynamic.** In the current sandbox `APP_ACCESS` returned app id `3`, not the older clean-runtime id `2`. Clients must use the id returned by `APP_ACCESS`; hardcoding `2` produced `APP_REQUEST_ERROR user hasn't accessed app yet` in this installation.
4. **Guest access is broader and stranger than “a Guest account”.** Any syntactically valid username is accepted as an anonymous socket user with any password. Invalid/blank usernames are not rejected; they are replaced with generated `Guest#N` identities.
5. **The shipped browser client makes all visitors share the exact user `Guest`.** Runtime confirmed 15 concurrent sessions for one user and clean `has gotten maximum sessions` errors for sessions 16–20. Because the shipped client hardcodes username `Guest`, only 15 simultaneous browsers using that unmodified client can share the game identity. Attackers can bypass this per-name cap by choosing arbitrary valid usernames, so it is not a meaningful anti-abuse control.
6. **`/lucky-wheel` and `/lucky-wheel/dashboard` are empty generated extension shells, not real implemented dashboard features.** They return anonymous `200` pages with only admin chrome/title. The only real admin controller route is `GET /lucky-wheel/settings`, which is authentication-protected and renders only the `Reward Table` heading.
7. **The theme takeover is now runtime-confirmed.** With the theme active, `GET /` returns `302 /index.html`, and `/index.html`, `/js/game.js`, `/js/socket.js` and the wheel images are served from root static paths.
8. **The previous “no SQL” claim needs nuance.** Lucky Wheel owns no schema and no plugin migration ran, but the admin jar is contaminated with a copy of core `scripts/ezyplatform-tables.sql`. That is dead scaffolding in the tested install path, not a Lucky Wheel migration.
9. **Rate limiting is inherited, not a game budget.** A 120-request burst triggered the platform `max request per second` error and disconnect, but slower spins continued without error. There is still no spin-specific per-user/IP/device budget or captcha.

## 1. Artifact inventory and supply chain

The zip contains all five lanes:

| lane | artifact | classes | decisive contents |
|---|---|---:|---|
| admin-plugin | `lucky-wheel-admin-plugin-0.0.1.jar` sha256 prefix `46adfbc76ec868d3` | 1 | `SettingsController`; contaminated core scaffolding/static resources |
| web-plugin | `lucky-wheel-web-plugin-0.0.1.jar` sha256 prefix `5797582055a2a788` | 1 | `/api/v1/lucky-wheel` echo controller |
| theme | `lucky-wheel-theme-0.0.1.jar` sha256 prefix `6c07e781caa7f0b9` | 1 | root redirect controller plus game client assets |
| socket-plugin | `lucky-wheel-socket-plugin-0.0.1.jar` sha256 prefix `d3bb4b348f724798` | 3 | zone entry loader and USER_LOGIN logger |
| socket-app | `lucky-wheel-socket-app-0.0.1.jar` sha256 prefix `c91847d0e6c96d47` | 7 | request controller, wheel service/entities |

Other exact artifact facts:

- outer zip entries are dated 2023-05-01; jars were built with Maven 3.6.3 and JDK 1.8 bytecode level 52;
- the marketplace installer fetched package signing keys and a signature and printed `lucky-wheel installed successfully`;
- `wheel.json` sha256 is `a4342c878847a72f8bbcb3bf1d9f6c7590e60e3ecd910d84775fd950863591b2`;
- `javassist-3.20.0-GA.jar` sha256 `d7691062fb779c2381640c8f72acba2c23873b01c243866d41c15dc4c8848ea2` is duplicated in the admin, web-plugin and theme lanes;
- the browser client bundles Phaser `v2.4.2` (2015) and `ezyclient-1.0.3.min.js`; no CVE matrix was independently established, so this is a maintenance/supply-chain risk rather than a claim of specific vulnerabilities;
- no license/notice files were found inside the module jars for the bundled third-party assets. Module headers point to the EzyPlatform license URL, but third-party notices are absent.

### 1.1 Packaging contamination

The admin jar has 439 entries but only one Lucky Wheel class. It embeds a large AdminLTE/core static tree, core templates, `.gitignore`, `scripts/ezyplatform-tables.sql`, default configuration files, `encryption-keys.txt` and `platform-key.txt`. The web-plugin and theme jars also embed `encryption-keys.txt`, `platform-key.txt`, `setup.properties` and default server properties.

Important calibration:

- the two `encryption-keys.txt` lines are high-entropy 32-character values and `platform-key.txt` is a 64-hex-character value; values are deliberately not reproduced here;
- they are identical across the admin/web/theme jars but are **not** the core hardcoded fallback key documented in the core architecture corpus;
- they do not match the sandbox deployment's `settings/platform-key.txt`;
- in the tested standard runtime these jar resources are not exposed as downloadable files. Requests such as `/encryption-keys.txt` return the generic HTML error/theme shell, not key material;
- nevertheless, publishing generated key-shaped material and hardcoded local datasource defaults inside a marketplace artifact is poor supply-chain hygiene and dangerous if copied into embedded/test deployments. Treat it as packaging contamination, not proof that a production server key has leaked.

## 2. Data ownership and migration boundary

Runtime schema census after installation and gameplay:

```sql
SHOW TABLES LIKE '%lucky%';  -- empty
SHOW TABLES LIKE '%wheel%';  -- empty
```

`ezy_run_script_histories` contains only the platform's own `ezyplatform-tables.sql` row; no Lucky Wheel module row exists. Therefore:

- Lucky Wheel owns zero tables;
- no Lucky Wheel migration executed in the tested install;
- there is no spin history, winner table, prize fulfillment table, user wallet table or audit trail;
- uninstall cleanup has no plugin-owned SQL data boundary.

The copied core `scripts/ezyplatform-tables.sql` inside the admin jar is not evidence of a plugin migration. It was not executed as a Lucky Wheel script in the runtime evidence.

## 3. HTTP/admin surface

### 3.1 Artifact routes

Only three HTTP controller classes exist:

| lane | class | route | behavior |
|---|---|---|---|
| admin | `SettingsController` | `GET /lucky-wheel/settings` | returns view `lucky-wheel/settings` |
| web-plugin | `LuckyWheelController` | `GET /api/v1/lucky-wheel` | returns map `{"name":"lucky-wheel"}` |
| theme | `HomeController` | `GET /` | redirects to `/index.html` |

No state-changing HTTP endpoint exists.

### 3.2 Runtime matrix

Anonymous web lane:

```text
GET /                    -> 302 http://127.0.0.1:18080/index.html
GET /index.html          -> 200 text/html, 466 bytes
GET /js/game.js          -> 200 text/javascript
GET /images/wheel.png    -> 200 image/png
GET /api/v1/lucky-wheel  -> 200 {"name":"lucky-wheel"}
```

Anonymous/admin authenticated admin lane:

```text
GET /lucky-wheel           anonymous -> 200 empty generated shell, title Lucky Wheel
GET /lucky-wheel/dashboard anonymous -> 200 empty generated shell, title Dashboard
GET /lucky-wheel/settings  anonymous -> 302 /login
GET /lucky-wheel/settings  admin     -> 200, renders <h3>Reward Table</h3> only
GET /lucky-wheel           admin     -> 200 empty generated shell
GET /lucky-wheel/dashboard admin     -> 200 empty generated shell
```

Positive control: admin `/` and `/users` redirect anonymous clients to `/login`. Negative control: `/does-not-exist` also returns an anonymous `200` admin error/shell page. Thus the anonymous `200` extension shells are not proof of a sensitive dashboard exposure; they are proof that Lucky Wheel's menu/index/dashboard destinations are unimplemented generated shells.

`menus.properties` advertises:

```text
extensions.lucky_wheel=/lucky-wheel
extensions.lucky_wheel.settings=/lucky-wheel/settings
extensions.lucky_wheel.dashboard=/lucky-wheel/dashboard
```

Only `settings` has a backing controller. `dashboard` has no controller or content at all.

## 4. Socket startup and activation boundary

The compose service does not manage the socket lane. A manual `SocketStartup` process was started inside the disposable container.

With a correct modules classpath, boot evidence was:

```text
SocketSettingsDecorator zone: lucky-wheel added plugin: lucky-wheel
SocketSettingsDecorator zone: lucky-wheel added app: lucky-wheel
start zones: [game, chat, admin, lucky-wheel, user]
start plugins: [lucky-wheel]
start apps: [lucky-wheel]
socket server start successfully!!!
```

This resolves an important activation nuance: the module metadata is enough for `SocketSettingsDecorator` to add the zone/plugin/app dynamically; `lucky-wheel` does not have to be present in the static `<zones>` list in `ezy-settings.xml`.

The decisive classpath correction is:

```text
socket/plugins/lucky-wheel/lib/*
socket/apps/lucky-wheel/lib/*
socket/plugins/lucky-wheel/resources     # exact directory, not resources/*
```

When the resource directory was missing, boot still printed `start apps: [lucky-wheel]`, but the bean context logged:

```text
skip bean org.youngmonkeys.lucky_wheel.app.controller.RequestController
skip bean org.youngmonkeys.lucky_wheel.app.service.WheelService
Caused by: java.lang.IllegalArgumentException: argument "src" is null
at WheelService.loadWheelFromJsonFile
```

This is a fail-open operational trap: the app appears started while its only request controller is absent.

## 5. Socket authentication/session matrix

A stdlib Python websocket client was built against the disposable container's websocket listener. Wire protocol was JSON `[commandId,data]` without compression negotiation.

Login matrix:

```text
lucky-wheel / Guest / 123456     -> LOGIN success, socketUserType ANONYMOUS
lucky-wheel / Guest / wrong      -> LOGIN success, socketUserType ANONYMOUS
lucky-wheel / Attacker1 / x      -> LOGIN success, username Attacker1, ANONYMOUS
lucky-wheel / ab / x             -> LOGIN success as generated Guest#1
lucky-wheel / bad!name / x       -> LOGIN success as generated Guest#2
lucky-wheel / blank / x          -> LOGIN success as generated Guest#3
no-such-zone / Guest / 123456    -> LOGIN_ERROR [7,"zone not found"]
chat / Guest / 123456            -> LOGIN_ERROR [4,"invalid token"]
```

The zone config permits guest login, uses guest prefix `Guest#`, permits 15 sessions per user and has `userNamePattern ^[a-zA-Z0-9_.#]{3,36}$`. Runtime shows that invalid names are normalized into generated guests instead of rejected.

Concurrency matrix for one username:

```text
20 simultaneous CapProbe connections:
15 x LOGIN success, all same socket user id
5  x LOGIN_ERROR [5,"has gotten maximum sessions"]
```

This exactly confirms the 15-session cap. It also confirms the shipped-client availability trap: all unmodified browsers use the same `Guest` username, so the sixteenth simultaneous game client can be denied even though different visitors are physically distinct. Conversely, an attacker can choose many distinct valid usernames up to zone capacity, so the cap is not a meaningful global anti-abuse boundary.

## 6. Spin command/security matrix

After valid login/access, the current sandbox returned:

```text
APP_ACCESS [30,["lucky-wheel"]] -> [30,[3,"lucky-wheel",[]]]
```

The app id `3` was then used. Matrix:

```text
spin {}                 -> [31,[3,["spin",{"result":N}]]]
spin null               -> same success shape
spin "x"                -> same success shape
spin []                 -> same success shape
spin {"x":20000 bytes}  -> same success shape
unknown command         -> no response observed
unknown app access      -> no response observed
app id 0 / 999          -> no response observed
valid but non-accessed app ids 1/2 -> [35,[1,"user hasn't accessed app yet"]]
```

There is no payload schema validation because the handler accepts only session/user and ignores request data. Any payload that reaches the handler still triggers a spin and therefore can consume stock.

A 120-request burst completed in about 0.076 s and produced successful spin responses plus:

```text
[10,[0,"max request per second"]]
[14,[6]]
websocket close
```

The platform settings explain this inherited boundary: `session-max-request-per-second value=120 action=DISCONNECT_SESSION`. A slower 60-spin sequence at ~30 ms intervals produced no errors. This is not a spin budget; it only rate-limits one connection. Multiple connections/users can still consume global stock, and slower single-connection play is unrestricted.

## 7. Stock, randomness and persistence — decisive corrected semantics

Default `wheel.json`:

```text
index 0 KEY       quantity 1000 ratio 10
index 1 STAR 50   quantity 1000 ratio 10
index 2 STAR 500  quantity 1000 ratio 10
index 3 EMPTY     quantity 0    ratio 20
index 4 STAR 200  quantity 0    ratio 10
index 5 STAR 100  quantity 0    ratio 10
index 6 STAR 150  quantity 0    ratio 10
index 7 EMPTY     quantity 0    ratio 20
```

`WheelService` artifact bytecode:

1. loads `wheel.json` once in `postInit`;
2. builds cumulative ranges as `(int)(ratio / 100.0 * 1,000,000)`;
3. picks `ThreadLocalRandom.current().nextInt(1000000)`;
4. inside a synchronized lock, returns EMPTY immediately;
5. for a non-EMPTY fragment with `quantity > 0`, decrements quantity once and returns the index;
6. otherwise falls back to a uniformly random fragment from the list of EMPTY fragments.

`RequestController` then calls `decreaseQuantity(result)` again. That method also synchronizes and decrements positive quantity by one. The allocation check itself is lock-protected, so the primary race is not overselling; the defect is deterministic double consumption.

Controlled runtime proof used a sandbox-only temporary wheel:

```text
index 0: quantity=2, ratio=100
all other fragments: quantity=0, ratio=0
```

Observed sequence:

```text
spin 0 -> {"result":0}  (KEY)
spin 1 -> {"result":3}  (EMPTY)
spin 2 -> {"result":7}  (EMPTY)
subsequent spins -> only 3/7
```

Cross-user proof after restarting the same controlled wheel:

```text
StockUserA first spin  -> {"result":0}
StockUserB first spin  -> {"result":3}
StockUserA second spin -> {"result":7}
StockUserB second spin -> {"result":7}
```

This proves both double decrement and one global shared stock across independent anonymous users. Restarting the socket process reloaded `quantity=2` and allowed index 0 again, proving in-memory reset rather than persistence.

The original file was restored byte-for-byte afterward; restored sha256 matched artifact hash `a4342c878847a72f8bbcb3bf1d9f6c7590e60e3ecd910d84775fd950863591b2`.

A slower 60-spin default-config sequence produced support set `{0,1,2,3,7}` with counts `{0:6, 1:7, 2:1, 3:20, 7:26}`. Zero-quantity STAR indexes 4/5/6 never appeared. Because stock is shared and mutable, these counts are a support-set probe, not a statistically clean probability measurement.

## 8. Browser client/trust boundary

`socket.js` hardcodes:

```js
return [ZONE_NAME, "Guest", "123456", []];
client.connect("ws://127.0.0.1:2208/ws");
```

Consequences:

- every browser uses the same `Guest` username and password-like string;
- the client ignores the platform-generated `ezyweb.websocketUrl` setting;
- plaintext `ws://` is hardcoded, not `wss://`;
- a real non-local deployment cannot work without editing the artifact or intercepting the client because `127.0.0.1` means the visitor's own machine;
- HTTPS deployment would hit mixed-content restrictions even if the socket backend were reachable;
- the Docker sandbox does not publish host port 2208, so the shipped browser page cannot connect end-to-end in the default compose topology even though the socket server is healthy inside the container.

`game.js` sends a spin on every click without checking `canSpin`; `canSpin` only gates local animation. Multiple clicks therefore send multiple stock-consuming server spins. The single global `prize` variable is overwritten by responses, so overlapping responses can corrupt the animation/result mapping. This is a client integrity defect, not a server fairness control.

The visual prize labels align with default indexes 0–7, but the server response contains only `result` index. It does not return prize type/value and does not record a win anywhere.

## 9. Theme/static takeover and operational exposure

Runtime confirmed the hard root takeover:

```text
GET / -> 302 /index.html
```

The client uses absolute `/js/` and `/images/` paths. There is no configurable mount point. Lucky Wheel therefore cannot safely coexist with a normal site on the same hostname root. Use a separate hostname/subdomain/instance or a carefully designed reverse proxy.

The socket listener shares port 2208 with the platform websocket management plane. In the disposable runtime `GET /management/health-check` on that port returned unauthenticated `200 OK`. This is an inherited socket-platform exposure, not a Lucky Wheel feature, but it becomes operationally relevant because using the demo requires exposing/reproxying the realtime lane. Do not expose the port publicly without a hardened proxy and a separate review of the socket management plane/core credentials.

## 10. Integration boundary

Artifact-wide search found no ecommerce/ezygame/wallet/payment/repository/service integration beyond the socket framework's session/user objects. Precisely:

- no database repository or JDBC usage;
- no ecommerce/ezygame class references;
- no wallet/points/prize grant call;
- no spin audit/event publication;
- no user account linkage in plugin code;
- no outbound network integration.

KEY and STAR are display labels/data types only. There is no server-side reward effect besides stock mutation.

## 11. Honest unresolved questions

The following remain open and are registered in `open-questions.md`: production proxy/TLS pattern, generated admin-shell authorization intent, packaging-contamination reachability in embedded runtimes, custom wheel validation/error behavior, and exact third-party CVE exposure.

## 12. Cleanup and residual state

- `wheel.json` was restored byte-for-byte after controlled stock mutation.
- No Lucky Wheel database rows/tables exist to clean.
- The manually started socket process was stopped after verification.
- The lucky-wheel theme was deactivated and the prior consulting theme reactivated; after restart `/` returned a normal 200 consulting page rather than the wheel redirect. Lucky-wheel modules otherwise remain installed/active in the disposable sandbox.
