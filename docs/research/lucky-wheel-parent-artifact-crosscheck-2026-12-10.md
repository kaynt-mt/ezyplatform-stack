# Lucky Wheel 0.0.1 parent artifact cross-check — 2026-12-10

**Status:** `PARENT-ONLY`; independent artifact lane creation failed with `out_of_quota`.

This file is the parent spot-check record for decisive artifact claims in [lucky-wheel-deep-dive-2026-12-10.md](lucky-wheel-deep-dive-2026-12-10.md). Values of key-shaped files are deliberately withheld.

## Confirmed artifact facts

1. Zip sha256 `de60d9716ce324ef933fa288e529357958f1f8cf270ecb984782705c11817c20`, size `6,072,781`, 56 entries.
2. Five module lanes exist exactly once each. Class counts: admin 1, web 1, theme 1, socket-plugin 3, socket-app 7.
3. `SettingsController` has only `@Controller` and `@DoGet("/settings")` and returns the `lucky-wheel/settings` view.
4. `LuckyWheelController` has class prefix `/api/v1`, `@DoGet("/lucky-wheel")`, and returns only `name=lucky-wheel`.
5. `HomeController` has `@DoGet("/")` and returns `Redirect.to("/index.html")`.
6. `WheelService.spin()` decrements positive non-EMPTY quantity inside the service lock before returning the index.
7. `RequestController.spin()` invokes `spin()` and then invokes `decreaseQuantity(result)` before responding. This is the direct bytecode basis for the double-decrement finding.
8. `decreaseQuantity` synchronizes separately; the two decrements are not one atomic compound operation, although the stock allocation check in `spin()` itself is lock-protected.
9. `wheel.json` is a filesystem resource outside the socket-plugin jar, not a resource embedded in that jar.
10. `PluginEntryLoader$PluginEntry.allowRequest()` returns false; the socket plugin listens to USER_LOGIN but does not expose plugin-request handling.
11. `UserLoginController` only logs the username; it neither validates nor initializes game state.
12. `socket.js` hardcodes username `Guest`, password-like string `123456`, and `ws://127.0.0.1:2208/ws`.
13. `game.js` does not check `canSpin` before sending a server spin; the flag only gates local animation.
14. `menus.properties` advertises index/settings/dashboard entries while only settings has a backing controller.
15. The admin jar embeds core scaffolding: `scripts/ezyplatform-tables.sql`, AdminLTE/static assets, templates, `encryption-keys.txt`, `platform-key.txt`, `setup.properties` and default server properties. Web/theme jars also embed key-shaped skeleton files. These are packaging contamination; standard-runtime static exposure was not observed.
16. `javassist-3.20.0-GA.jar` is duplicated in admin/web/theme lanes. Browser dependencies include Phaser 2.4.2 and ezyclient 1.0.3. No exact CVE verdict is claimed.
17. No module jar contains license/notice files for bundled third-party assets.
18. Artifact-wide search found no JDBC/repository/ecommerce/ezygame/wallet/payment integration.
19. No Lucky Wheel-owned SQL migration exists. The copied core schema file is not a plugin migration.
20. `wheel.json` uses ordered indexes 0–7 matching the browser visual labels in the shipped configuration.
