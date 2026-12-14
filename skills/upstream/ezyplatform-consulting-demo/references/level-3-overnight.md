# Level 3: requirements today, a real demo tomorrow

Goal: by the next morning the consultant has a tested demo on the client's demo site, with real server code where the requirements need it, a short demo video or screenshots, and a report they can forward. This is the only level that writes plugins.

Helper skills: `fetch-skills develop workflow vps`.

## 1. Spec (with the consultant, before they leave)

- Gather inputs: the ledger, the notes, the transcript (`transcribe` for recordings) and the client's sample documents in `inputs/`.
- Write `notes/spec.md` in the consultant's language, one section per module:
  - actors and roles;
  - data (entities and fields);
  - flows and statuses;
  - screens (admin vs website);
  - notifications;
  - integrations;
  - acceptance checks ("Trưởng phòng duyệt được đề xuất ≤ 50 triệu; > 50 triệu chuyển giám đốc").
- Mark assumptions clearly. Every open question becomes `needs-info`; pick a reasonable default for the demo and write it down.
- Agree on scope with the consultant: what must be in tomorrow's demo, what can be a page-app demo, what is phase 2. Do not start the night run without this OK.

## 2. Plan (token-saving workflow)

Follow the `token-saving-workflow` skill:

- Write `notes/plan.md` with small tasks: setup, scaffold, one task per entity/screen/API, test phases, report.
- Each task must be doable in one fresh session.
- Put the scaffold first: create the project with `ezyplatform-develop` (one admin plugin + one web plugin for the client's modules). Reuse market plugins (link them as dependencies and reuse their tables) instead of rebuilding users, customers, products, files or mail.
- Use the project's generators (CRUD screens, pagination, settings pages) instead of writing repetitive layers by hand.
- Configure notifications (`notify.py`) so the consultant knows when the run finishes or is blocked.

## 3. Build overnight

- `run_tasks.py` runs the queue, one task per session. Each task ends with its own check (build, unit test, API call).
- Page apps from level 1-2 become real: implement the web API contract in `page-app.md` ("API contract") in the new web plugin, switch the app to `--store api` (`app-push <slug> --store api`), and keep the same UI. The `demo` items now become `live`.
- Deploy to the demo site:
  - export with `ezydev`;
  - install the plugin on the VPS (`ezyplatform-vps`: `put` the zip, `cli "install ..."`, activate, restart);
  - take `vps.py backup --label before-<module>` first.

## 4. Test like the client will use it

- End to end in a real browser for every acceptance check: each role, desktop and mobile, the languages the client uses.
- Save screenshots in `reports/screens/`.
- Run `web-check` for the public pages.
- Check the admin screens show the data created on the website and the other way round.
- Fix and re-run only the failing and affected checks.
- A requirement is `live` only after its checks pass on the demo site, not when the code compiles.

## 5. Deliver in the morning

`report --lang <client lang>` plus `reports/delivery-<date>.md`:

- links to open, and accounts for each role (created for the demo, shared with the consultant only, never in the report the client gets);
- what each requirement became: real, demo or next phase;
- the open questions;
- known limits;
- the effort for the next phase in days per module.

Do not include prices: the consultant quotes. Give the consultant the report, the screenshots and a 5-line summary to send. Keep the workspace and the plan: the next round of feedback continues from them.

## Safety

- The overnight run touches only the client's demo site and the new project folder.
- No paid purchases or new servers without the consultant's earlier OK.
- If a task is blocked (missing information, a failing dependency), the runner stops and notifies. Do not guess past a blocker that changes the business result.
