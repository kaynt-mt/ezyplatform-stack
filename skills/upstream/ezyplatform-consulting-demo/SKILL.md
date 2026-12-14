---
name: ezyplatform-consulting-demo
description: Help a software consulting team answer a business client's requirements on EzyPlatform as fast as possible, during and right after a meeting, at three speeds - level 1 "live": each requirement the client says is turned into a working result within minutes (market plugins configured through the admin API, sample data, or a page app on EzyArticle that keeps its data in the browser or uses existing plugin APIs, no build, no restart); level 2 "in-session demo": a batch of requirements is triaged, planned and shown as a clickable demo before the meeting ends; level 3 "next-day demo": requirements from notes, a transcript or a recording become a spec, a plan of small tasks and real plugins (built with ezyplatform-develop, run task by task with the token-saving workflow), tested end to end and delivered with a demo link and a report the next day. Asks the consultant where the demo runs (prepared VPS by default, ezyplatform-vps), makes sure EzyLogin is installed with CLI login on so everything else is automatic, keeps a requirement ledger, a change log with backups and rollback, maps needs to market plugins, scans plugin jars for their APIs, and writes the meeting report. Use when a consultant / presales / BA asks to "demo ngay cho khách", "tư vấn triển khai", "khách yêu cầu đến đâu làm đến đó", "demo trong buổi họp", "gửi demo hôm sau", "đáp ứng yêu cầu khách hàng bằng EzyPlatform", "dựng nhanh hệ thống cho doanh nghiệp", or wants to turn client requirements into an EzyPlatform demo.
---

# EzyPlatform consulting demo (live, in-session, next day)

The user is a **consultant** sitting with (or just back from) a business client. The client describes what their company needs; your job is to show it working on EzyPlatform as fast as the chosen level allows, and to be honest about what is real and what is simulated. Talk to the consultant in their language, briefly; they relay to the client. Things the client will read (pages, reports) are in the client's language.

`<skill>` is the folder of this file. Tool: `python3 -I <skill>/scripts/ezyconsult.py <command>` (Python 3.8+, standard library only; Windows: `py -3`). Run it from the consultant's working folder: it keeps everything under `consulting/<client>/`.

| File | When |
|---|---|
| `references/setup.md` | step 1: infrastructure questions, demo site per client, EzyLogin CLI, base plugins |
| `references/intake.md` | step 2: capture requirements (typed, transcript, recording), questions per need, triage |
| `references/capability-catalog.md` | step 2-3: business need → market plugin / page app / new plugin, and the level each fits |
| `references/level-1-live.md` | level 1 loop |
| `references/level-2-session.md` | level 2 batch and demo script |
| `references/level-3-overnight.md` | level 3 spec, plan, build, test, delivery |
| `references/page-app.md` | writing a page app (template, `EzyDemo` store API, roles, quality rules, API contract for level 3) |

## Commands

| Command | What it does |
|---|---|
| `fetch-skills [vps install develop workflow landing admin-customize] [--force]` | download helper skills from the EzyPlatform skill library (always includes `ezylogin`); prints `RESULT_<NAME>=<folder>` |
| `init <client> --admin-url A [--web-url W] [--lang vi] [--industry x]` / `use <client>` | create/switch the client workspace (`consulting/<client>/`: `client.json`, `ledger.json`, `apps/`, `inputs/`, `reports/`, `notes/`, `changes.jsonl`) |
| `check` | admin up, EzyLogin + CLI login, token, web URL, EzyArticle; `READY` or `NEED <code>` (exit 3) |
| `market [words] [--category c] [--refresh]` | search the ezyplatform.com market (name, category, short description, price, module types) |
| `plugins <names>` / `install <names> [--paid-ok] [--no-restart]` | status with `ACTION=`; install/upgrade/activate with dependencies, **one** restart at the end |
| `req-add "text"... [--file f] [--source typed\|transcript\|audio\|document] [--level n] [--way w] [--plugins a,b] [--estimate e]` | add requirements (`R001`...) |
| `req-set R001 [R002] [--status s] [--level n] [--way w] [--plugins] [--estimate] [--note] [--link URL]` / `req-list [--status s]` | update / list the ledger. Status: `new`, `live`, `demo`, `next-session`, `overnight`, `needs-info`, `not-fit`, `dropped`. Way: `config`, `page`, `plugin`, `answer` |
| `report [--lang vi\|en] [--with-admin] [--out f]` | meeting report (markdown) from the ledger |
| `app-new <slug> --title T [--store local\|api] [--req R001]` | page app from the template in `apps/<slug>/` |
| `app-build <slug>` / `app-push <slug> [--store local\|api] [--draft]` | build `dist/content.html` (inlines CSS/JS/seed/config) / build, back up the server version, save as a published standalone page; prints `RESULT_URL` |
| `app-restore <slug> [--backup f]` / `app-list` | put a backup back / list apps |
| `call METHOD PATH [--json S \| --json-file F] [--web] [--backup-get PATH]` | admin API with the token (`--web`: public site API, no token); writes are logged in `changes.jsonl` |
| `changes [--last n]` | what was changed on the demo site |
| `web-check --path /p [--expect TEXT]` | load public pages, report HTTP errors and unrendered markers |
| `transcribe <audio> [--lang vi] [--model small]` | recording → `inputs/<name>.txt` (needs `whisper` or `whisper-ctranslate2`) |
| `api-scan <jar or folder>... [--filter /uri] [--api-only] [--fields] [--admin-module m]` | list the HTTP endpoints of plugin jars (method, URI, query params, body class and its fields), no JDK needed. Admin plugin URIs get the `/<module>` prefix the admin adds (detected from the path) |
| `local-bootstrap --dir <install dir>` | EzyPlatform installed by `ezyplatform-install` on this computer (native or Docker): install + activate EzyLogin with `cli.sh`, turn on CLI login in `ezy_settings` (old value backed up), restart, verify |
| `local-jars <modules> --dir <install dir> --out <folder>` | copy the module jars out of a local/Docker install into `<folder>/<module>/<type>/` for `api-scan` |

Exit code `0` done, `3` `NEED <code>: <what to do>`, `1` error, `2` (`call`) HTTP error.

## Rules

- **Demo site only.** Never point this skill at the client's production system. Every workspace is a demo site the consultant controls (`init` marks it `demoSite`). If the consultant wants to work on a real system, stop and tell them to use the normal delivery process.
- **Honest labels.** Anything simulated (page app data in the browser, sample data, a screen without backend) is called a demo, carries the `Bản demo / Demo` badge, and is listed under "demo" in the report. Never let the client believe simulated data is stored on the system. Never invent prices, legal/tax rules, integrations or performance numbers; mark unknowns as `needs-info`.
- **Speed over polish, but never broken.** At level 1 a requirement is answered in minutes; at level 2 the whole batch before the meeting ends. Pick the fastest way that is real enough: configure an existing plugin > page app with existing plugin APIs > page app with browser data > "answer" (explain how and when). New plugin code only at level 3.
- **One restart per batch.** Installing plugins restarts admin and web (1-3 minutes): group installs (`install a b c`), do them before the meeting when possible, and warn the consultant before a restart during a meeting.
- **Everything is recorded.** Every requirement goes into the ledger the moment it is heard; every write goes through `ezyconsult.py` (backups + `changes.jsonl`), so any change can be shown, explained and rolled back.
- **Secrets.** Never ask for or print passwords, tokens, API keys or the client's personal data. Logins go through EzyLogin CLI (the consultant approves in the browser). Payment, mail and AI provider keys are typed by the consultant in the admin. Client documents and recordings stay in `consulting/<client>/inputs/` and are never uploaded anywhere else.
- **Paid plugins and spending** (market purchases, servers, domains): ask the consultant first, every time.
- Save tokens: read narrowly, reuse the template and generators, never dump whole jars, logs or HTML into the context.

## Steps

### 1. Setup (before the meeting if possible)

Load `references/setup.md`. Ask the consultant **where the demo runs** (prepared VPS recommended, local only for a dry run), the client name, language and industry. Then:

```
python3 -I <skill>/scripts/ezyconsult.py fetch-skills vps
python3 -I <skill>/scripts/ezyconsult.py init <client> --admin-url <admin> --web-url <web> --lang vi --industry <x>
python3 -I <skill>/scripts/ezyconsult.py check
```

Fix every `NEED` (table in `setup.md`) until `READY`. Then install the base plugins and the industry preset from `capability-catalog.md` in **one** batch, and seed sample data that looks like the client's business (their product types, departments, roles; never real customer data).

### 2. Choose the level

Ask once, with a recommendation: "Khách muốn xem ngay từng yêu cầu (mức 1), xem demo cuối buổi (mức 2), hay nhận demo vào ngày mai (mức 3)?" Levels can mix: a meeting usually runs at level 1 for simple items, collects the rest for level 2, and sends the big ones to level 3. Record the level of each requirement.

### 3. Run the level

- Level 1: `references/level-1-live.md`.
- Level 2: `references/level-2-session.md`.
- Level 3: `references/level-3-overnight.md`.

All three use `references/intake.md` to capture and triage, `references/capability-catalog.md` to choose the way, and `references/page-app.md` for page apps.

### 4. Close

`req-list`, then `report` in the client's language. Show the consultant:

- what runs for real;
- what is a demo;
- what comes next (level 2/3), with estimates;
- what the client must provide.

Give them the demo links and remind them which items are simulated. Keep the workspace: the next session (or level 3 overnight) continues from the ledger.

## Report to the consultant

Short, in their language: demo links (web, and admin pages to show), what each requirement became (real / demo / next step), plugins installed, restarts done, open questions for the client, and how to roll back (`changes`, `app-restore`, VPS backups). No code, tokens or logs unless asked.
