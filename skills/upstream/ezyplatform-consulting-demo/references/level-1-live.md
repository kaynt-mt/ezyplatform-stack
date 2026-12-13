# Level 1: each requirement, live

Goal: the client says something, and within minutes they see it on the demo site. The loop below must stay short. No build, no restart if avoidable, no long explanations.

## Before the meeting (needed to be fast)

- `check` prints `READY`; base plugins and the industry preset are installed and seeded (`setup.md`).
- The demo site's home page and admin are open in two browser tabs on the consultant's screen.
- One empty page app exists for the client: `app-new <client>-app --title "<Client name>"`. Brand colors are set in `app.css` (`--primary`), the brand name and roles in `app.js` / `meta.json`, and it has been pushed once. Adding a screen to an app that already works is much faster than starting a new one.

## The loop (per requirement)

1. `req-add "<requirement>" --level 1`, then say in one line what you will do: "Em bật module CRM và tạo 5 khách hàng mẫu" or "Em dựng màn đề xuất mua sắm có duyệt 2 cấp, dữ liệu demo lưu trên trình duyệt".
2. Choose the way (`capability-catalog.md`):
   - **config**:
     - `plugins <name>`. If the plugin is missing, ask "cần cài <name>, hệ thống khởi động lại khoảng 2 phút, làm luôn hay gom lại cuối buổi?", then `install`.
     - Configure through the admin API: `api-scan` the jar once and keep the endpoint list in `notes/api-<plugin>.txt`. Then `call PUT/POST ... --backup-get <GET path of the same object>`.
     - Seed 3-10 realistic records.
     - Give the consultant the admin URL of the screen to show.
   - **page**: add the screen to the client's page app (`page-app.md`): a route in `app.js`, its strings, its seed collection. Then `app-push <slug>` and give the URL with the hash route (`<web>/<slug>#/requests`).
   - **answer**: 3-5 lines the consultant can say, plus the link to the plugin docs when there is one.
3. Check it yourself before handing over. For a page: `web-check --path /<slug>`, then open it in a browser at desktop and 375 px. For config: GET the object back. A broken screen in front of the client costs more than one more minute.
4. `req-set R00x --status live|demo --way ... --link <url>`. Use `live` only when the data really is stored on the system. Use `demo` for browser data, sample-only screens or mocked integrations.

## Time boxes

- Config change or seed: about 2 minutes.
- New screen in the page app (list + form + details): 3-5 minutes.
- Changing a screen the client just saw (rename fields, add a status, change colors): 1-2 minutes.
- When the time box is not enough, say so, keep a simplified version (`demo`), and move the full item to level 2 or 3 (`req-set --status next-session|overnight`).

## Changes and undo

- The client changes their mind: edit and `app-push` again. Every push keeps the previous server version in `apps/<slug>/.backups/`; `app-restore <slug>` puts the last one back.
- API changes: `changes` lists them. Undo with the backup saved by `--backup-get` (PUT it back), or delete what was created.
- Do not delete demo data the client may still want to see until the meeting ends.

## Talking points while you work

Fill waiting time with short questions from `intake.md` ("Trên 50 triệu thì ai duyệt tiếp ạ?"). The answers sharpen the next item.
