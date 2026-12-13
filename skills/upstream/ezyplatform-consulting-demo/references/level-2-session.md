# Level 2: a batch of requirements, demo before the meeting ends

Goal: the client lists what they need, the consultant keeps talking with them (or takes a break), and before the meeting ends they click through a demo that covers the list. Typical time: 30-120 minutes.

## 1. Capture and confirm (5 minutes)

- Add the whole list to the ledger (`req-add --file` or one call per item). Triage each item (`intake.md`).
- Give the consultant a plan as a short table: requirement, way (config / page / answer / level 3), what the client will see, minutes.
- Mark everything that needs new server code as level 3 ("gửi demo ngày mai"). If a page app can still show its flow today, plan that too.
- Get one "OK" from the consultant, or let them drop or reorder items. Do not start before the OK.

## 2. Build in this order

1. **Installs first, all together**: `install a b c` → one restart. Tell the consultant when it starts and ends.
2. **Config and seed** for each config item (`level-1-live.md` loop, without stopping to show each item).
3. **Page app screens**: one app for the client with one route per requirement, sharing the nav, brand and roles. Keep the seed data consistent: the same people, departments and products everywhere.
4. **Glue**:
   - a home/dashboard route that links every demoed item;
   - links from the page app to the real admin screens of the configured plugins;
   - role switching for the approval flows.
5. **Real data where it is cheap**: a screen that only reads data an installed plugin already exposes on the web (GraphQL, public web APIs, EzySupport contact form) uses it through `EzyDemo.defineApi` with `always: true`. That screen is then `live` for reading. Everything it writes stays in the browser unless the plugin has a web API for that write.

Every 15-20 minutes, send the consultant a one-line progress update ("Xong 4/7: CRM, kho, đề xuất mua sắm, dashboard; đang làm chấm công").

## 3. Self-test before showing

For each requirement, follow the demo path in a browser (Playwright/Chrome tools if available):

- desktop and 375 px;
- each role;
- create → list → details → status change;
- reload the page (the data must still be there);
- no console errors.

Run `web-check` for every page. Fix and push again. Only then hand over.

## 4. Demo script

Write `reports/demo-script-<time>.md` in the consultant's language: the order to show items, for each item the URL, the 2-4 clicks, the one sentence to say, and what is demo vs real ("Lưu ý: dữ liệu màn này lưu trên trình duyệt, bản chính thức sẽ lưu trên máy chủ, có ở bản gửi ngày mai"). Keep it to one screen per item.

## 5. After the demo

- Record the client's reactions as new requirements or notes (`req-add`, `req-set --note`).
- `report` gives the minutes the consultant sends after the meeting.
- Items marked `overnight` go to `level-3-overnight.md`.
