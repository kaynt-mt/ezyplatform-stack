# Reading EzyPlatform code to understand a feature

EzyPlatform projects follow one layering; once the endpoint is found in `api-index.md`, read along it:

1. **Controller** (`controller/api/*Controller.java`, `@Api`, `@Controller("/api/v1")`, `@DoGet/@DoPost/@DoPut/@DoDelete`): the URI, `@EzyFeature` (permission name), `@RequestBody` class, `@RequestParam`/`@PathVariable`, which validator and controller service it calls. Admin plugin URIs are prefixed with the plugin module name at runtime.
2. **Request** (`request/*Request.java`): the JSON body field names and types. Dates are epoch-millis `long`; money is usually a string; enums are their `name()`.
3. **Validator** (`validator/*Validator.java`): required fields, max lengths, duplicates, state checks and the error map they produce (`{"field":"required|invalid|duplicated|overLength|notFound"}`).
4. **Request-to-model converter** and **controller service** (`controller/service/*ControllerService.java`): defaults, multi-step orchestration, events.
5. **Service** (`service/*Service.java`, SDK and admin/web layers): the business rules and side effects (mails, notifications, stock, payments, event handlers `*EventHandler`), transactions.
6. **Repository** (`repo/*Repository.java`, `@EzyQuery`): which rows are read or changed; **entity** (`entity/*.java`, `@Table`) and the `*.sql` scripts in resources: columns, statuses, unique keys.
7. **Settings**: `*SettingService` getters (`SETTING_NAME_*` constants) say which setting changes the behaviour and its default.
8. **Views** (`templates/<module>/**.html`, `static/**.js`): what the admin page sends (field names, extra steps such as a second call after save). The JS of a screen is the most reliable example of a correct request.
9. **Jobs/appenders** (`*Appender`, `*Job`, scheduled executors): work that happens later, not in the request.

Tips:
- Start from the admin page the user would use: its menu entry (`menus.properties`) -> view controller -> template/JS -> the API it calls.
- `grep -rn "<setting or status value>"` across the platform and all plugins: plugins react to each other through events and shared tables.
- Decompiled code (CFR) loses comments and parameter names and inlines constants, so match by URI/literal strings rather than by names.
- Note the version you read: rules change between versions, always read the version the site runs (`ezyops.py discover`).
