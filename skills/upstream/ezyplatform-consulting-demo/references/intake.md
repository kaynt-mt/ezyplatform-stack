# Intake: capture and triage requirements

## Sources

| Source | How |
|---|---|
| Typed by the consultant during the meeting | `req-add "..."` as soon as it is said, one requirement per call (or several quoted strings). Do not wait for the full list. |
| Notes or a document (docx, pdf, email) | Read it and split it into requirements, one per line, in `inputs/<name>.txt`. Run `req-add --file inputs/<name>.txt --source document`. Show the list to the consultant before going on. |
| Transcript from the meeting tool | Save it to `inputs/`. Extract the requirements and decisions. Quote the transcript minute when useful (`[12:30] ...`). Run `req-add --file ... --source transcript`. |
| Recording (mp3, m4a, wav, mp4) | `transcribe <file> --lang vi` writes `inputs/<name>.txt`, then continue as a transcript. `NEED transcriber_missing` means the consultant installs `openai-whisper` (or `whisper-ctranslate2`) and `ffmpeg`, or exports a transcript from their meeting tool instead. Recordings stay local. |

## Writing a requirement

One line in the client's words, plus who uses it and the result they expect. Example: "Trưởng phòng duyệt đề xuất mua sắm trên điện thoại, quá 50 triệu cần giám đốc duyệt". Split compound requests ("quản lý kho và bán hàng online") into separate items. Keep facts the client gave (numbers, thresholds, document names) in `--note`.

## Questions that unblock most requirements

Ask only what changes the build. Offer a default the consultant can accept.

| Area | Ask |
|---|---|
| Who | Which roles use it (staff, manager, customer, partner)? Inside the company (admin) or public (website/app)? |
| Data | Which fields matter? Example document or Excel the client uses today? |
| Flow | Statuses and who moves an item between them; approval levels and thresholds |
| Notifications | Email, in-app, chat, Zalo OA? To whom? |
| Integrations | Existing software (accounting, HR, POS, e-invoice, bank, shipping)? Import/export Excel? |
| Scale | Number of users, branches, items per day (for level 3 estimates only) |
| Look | Brand colors and logo; mobile first? |

Unanswered items get `--status needs-info` with the question in `--note`. They go into the report so the consultant can follow up.

## Triage (for every requirement)

1. **Find the way** with `capability-catalog.md`:
   - `config`: an existing plugin does it. Install, configure, seed and show its admin or web screens.
   - `page`: a page app on EzyArticle. The data is kept in the browser, or comes from APIs of installed plugins.
   - `plugin`: needs new server code: new tables, background jobs, integrations, real permissions on new data.
   - `answer`: needs no build. Explain how EzyPlatform handles it (hosting, security, backup, licensing, scale).
2. **Find the level**:
   - `config` and `answer`: level 1.
   - `page`: level 1 if it is a single screen, otherwise level 2.
   - `plugin`: level 3. When a page app can still show the flow, make it a level 1-2 demo first and also add the level 3 item.
3. **Estimate**:
   - Level 1: minutes.
   - Level 2: up to the end of the meeting.
   - Level 3: one night per coherent module. Bigger scope gets a phase plan, not a promise.
4. `req-set R00x --level n --way w --plugins a,b --estimate "..."`.

When two requirements conflict, or a requirement contradicts something the client said earlier, tell the consultant right away and ask which one wins.
