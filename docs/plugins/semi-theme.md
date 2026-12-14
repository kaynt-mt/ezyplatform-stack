# semi-theme

Admin module for interface support; no Web theme.

- **Marketplace version on core 1.6.1:** `1.0.2`. Module metadata reports `1.0.1`.
- **Verified modules:** `admin-plugin`.
- **Installation:** **Blocked on core 1.6.1** — the package ships 5 Thymeleaf 3.1.7 incompatible `onclick` expressions in `modules/list.html` (details in the sandbox observations). Do not activate on 1.6.1. See the environment and general limitations in the [test report](test-report.md).

> **Core 1.6.3 confirmation:** core 1.6.3 still ships Thymeleaf 3.1.7, while semi-theme 1.0.2 still contains 5 incompatible `th:attr` onclick expressions; remain blocked. The distributed ZIP entries also carry a leading slash, so installers must strip it when extracting.

## Module map

| Lane / directory | Declared package | Declared runtime dependencies |
|---|---|---|
| `admin-plugin` — `admin/plugins/semi-theme` | `org.ltl.semi_theme` | Not declared |

## HTTP, UI, and resources

The paths below come from annotations in the JAR. Mount prefixes and access permissions may differ by lane; the URLs that were actually called are listed in the testing section.

**admin-plugin** — 1 method/URI combination identified; representative sample:

| Annotation HTTP | Class |
|---|---|
| `GET /settings` | `AdminSettingsController` |

- **admin-plugin – Template:** `modules/list.html`, `semi-theme/dashboards/admin.html`, `semi-theme/dashboards/scripts.html`, `semi-theme/dashboards/socket.html`, `semi-theme/dashboards/web.html`, `semi-theme/settings.html`.

- **admin-plugin – Static resources:** `css/newsemiv4/index.css`, `css/newsemiv4/index.min.css`, `css/recursive.css`, `css/semi/index.css` (+19).

## Data and migrations

- No occurrence of `CREATE TABLE` was found in the package’s standalone SQL files; this does not mean the module stores no data or does not use the core schema.

## JARs, configuration, and extension points

### admin-plugin

- **JARs inspected:** `semi-theme-admin-plugin-1.0.1.jar`; 3 top-level classes after deduplicating by package and class name within the lane. The SDK can appear in multiple lanes.
- **Notable packages:** `org.ltl.semi_theme.admin.controller.view`.
- **Controllers, services, and repositories (sample):** `AdminSettingsController`, `IndexController`.

Classes and resources show that extension points are packaged; they do not establish API stability or confirm that every handler path has run.

## Sandbox observations

**Blocked on core 1.6.1:** static inspection of the `1.0.2` ZIP found 5 Thymeleaf 3.1.7 incompatible `th:attr="onclick=|...|"` expressions in `semi-theme/admin/plugins/semi-theme/resources/templates/modules/list.html` (plus 1 benign static `onclick` attribute):

| Line | Expression |
|---|---|
| 62 | `th:attr="onclick=\|ezyadmin.showDeactivateModuleModal('${module.typeName}', '${module.name}', '${module.projectName}', '${module.version}')\|"` |
| 65 | `th:attr="onclick=\|ezyadmin.showActivateModuleModal('${module.typeName}', '${module.name}', '${module.projectName}', '${module.version}')\|"` |
| 69 | `th:attr="onclick=\|ezyadmin.showDeleteModuleModal('${module.typeName}', '${module.name}', '${module.projectName}', '${module.version}')\|"` |
| 97 | `th:attr="onclick=\|ezyadmin.onUpdateButtonClick('${module.name}')\|"` |
| 101 | `th:attr="onclick=\|ezyadmin.onRestartToApplyButtonClick(this, '${module.name}', '${module.projectName}', '${projectNewVersions.get(module.name)}')\|"` |

Thymeleaf 3.1.7 enforces restricted expression evaluation on `on*` event-handler attributes, including values written through `th:attr="onclick=|...|"`: string expressions are rejected and raise a `TemplateProcessingException` at render time. Rendering the modules list on core 1.6.1 would therefore fail unless the values are moved into `th:data-*` attributes and read from JavaScript with `this.dataset`. Do not activate this package on 1.6.1 until upstream ships a fixed template.

Carried forward from the 1.5.9 sandbox run (not re-run on 1.6.1): Admin `/semi-theme/` → 200; ZIP `1.0.2` declares `version=1.0.1` in `module.properties`. This is an Admin module, not a Web theme.

## Integration notes

Compare the Marketplace name, ZIP version, and actual module type. An Admin page titled “Unknown” does not prove that a theme rendered.
---

## Lane-B artifact refresh — 2026-12-10 (artifact-only)

The core-1.6.3 artifact still contains the same Thymeleaf 3.1.x-incompatible `th:attr="onclick=|...|"` expressions in the modules list template. The earlier static/runtime incompatibility conclusion therefore still applies: **do not activate semi-theme on core 1.6.x** unless a fixed upstream artifact appears; activation can break the admin modules page. Evidence: [lane-B artifact report](../research/free-plugin-lane-b-platform-infrastructure-2026-12-10.md#14-semi-theme).


[Back to the plugin index](README.md)
