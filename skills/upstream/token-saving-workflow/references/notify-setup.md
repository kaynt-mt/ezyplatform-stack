# Kết nối nhận thông báo cho runner

Cấu hình: `~/.claude/task-runs/notify.json` (hoặc `--notify-config <file>`, biến `TASK_NOTIFY_CONFIG`). Không đặt file này trong repo. Bí mật (token, URL webhook, chat id) để trong biến môi trường qua `<key>_env` (`token_env`, `url_env`, `chat_id_env`), khai báo biến trong `~/.zshrc` của người dùng; nếu ghi thẳng vào file thì `chmod 600`.

```json
{
  "channels": [
    {"type": "desktop", "events": ["all"]},
    {"type": "ntfy", "url_env": "TASK_NOTIFY_NTFY_URL"},
    {"type": "telegram", "token_env": "TASK_NOTIFY_TG_TOKEN", "chat_id_env": "TASK_NOTIFY_TG_CHAT"},
    {"type": "webhook", "format": "slack", "url_env": "TASK_NOTIFY_SLACK_URL"},
    {"type": "file", "path": "~/.claude/task-runs/events.jsonl", "events": ["all"]},
    {"type": "command", "command": "say \"$TASK_EVENT\""},
    {"type": "agent", "cwd": "/path/to/other/project", "events": ["run_finished"], "prompt": "..."}
  ]
}
```

Trường chung của mỗi kênh:
- `events`: `task_started`, `task_done`, `task_blocked`, `run_finished`, `cost_limit`, hoặc `all`. Mặc định `task_blocked`, `run_finished`, `cost_limit` (chỉ báo khi cần người dùng). `notify.py --test` luôn gửi tới mọi kênh.
- `detail`: `short` (mặc định: tên plan, sự kiện, ID việc, chi phí, session id) hoặc `full` (thêm mô tả việc và kết quả cuối). Kênh ra ngoài máy (ntfy, telegram, webhook) để `short` trừ khi người dùng đồng ý gửi nội dung việc ra dịch vụ đó.
- `disabled: true` để tắt tạm, `name` để phân biệt khi báo lỗi.

Sau khi cấu hình: `python3 ~/.claude/skills/token-saving-workflow/scripts/notify.py --test`, hỏi người dùng đã nhận chưa; `--show` in cấu hình đã ẩn bí mật. Lỗi gửi chỉ in ra stderr, không làm runner dừng.

## Kênh cho người dùng

### desktop (macOS, không cần cài gì)

Thêm `{"type": "desktop"}`. Lần đầu macOS có thể hỏi quyền thông báo cho Terminal / VS Code / Script Editor: bảo người dùng mở System Settings -> Notifications và bật cho ứng dụng chạy runner. Chỉ thấy khi đang ngồi ở máy.

### ntfy (push về điện thoại, dễ nhất)

1. Người dùng cài app ntfy (iOS / Android) hoặc mở https://ntfy.sh trên trình duyệt.
2. AI tạo tên topic ngẫu nhiên khó đoán (topic trên ntfy.sh công khai, ai biết tên là đọc được): `python3 -c "import secrets;print('ai-runner-'+secrets.token_hex(8))"`.
3. Người dùng bấm Subscribe topic đó trong app.
4. Đặt `export TASK_NOTIFY_NTFY_URL=https://ntfy.sh/<topic>` vào `~/.zshrc`, kênh `{"type": "ntfy", "url_env": "TASK_NOTIFY_NTFY_URL"}`.
5. Muốn riêng tư hơn: server ntfy tự host hoặc tài khoản có access token (`token_env`).

`task_blocked` và `cost_limit` gửi mức ưu tiên cao.

### telegram

1. Người dùng nhắn `/newbot` cho `@BotFather`, đặt tên, nhận token (dạng `123456:ABC...`).
2. Người dùng nhắn bất kỳ cho bot vừa tạo (hoặc thêm bot vào group rồi nhắn trong group).
3. AI lấy chat id: `curl -s "https://api.telegram.org/bot$TASK_NOTIFY_TG_TOKEN/getUpdates"` rồi đọc `result[].message.chat.id` (group có id âm). Không in token ra màn hình hay vào plan.
4. Đặt `TASK_NOTIFY_TG_TOKEN`, `TASK_NOTIFY_TG_CHAT` trong `~/.zshrc`, kênh `{"type": "telegram", "token_env": "TASK_NOTIFY_TG_TOKEN", "chat_id_env": "TASK_NOTIFY_TG_CHAT"}`.

### Slack / Discord / Google Chat / webhook bất kỳ

- Slack: tạo Incoming Webhook (api.slack.com/apps -> app -> Incoming Webhooks -> chọn channel), `"format": "slack"`.
- Discord: Server Settings -> Integrations -> Webhooks -> New Webhook -> Copy URL, `"format": "discord"`.
- Google Chat: Space -> Apps & integrations -> Webhooks, dùng `"format": "slack"` (cùng trường `text`).
- Dịch vụ khác (n8n, Zapier, Make, server riêng): `"format": "json"` gửi cả payload (`event`, `plan`, `task`, `kind`, `state`, `desc`, `cost_usd`, `total_cost_usd`, `session_id`, `note`, `text`).

### email, SMS, kênh khác

Dùng `command`: lệnh shell nhận `TASK_EVENT`, `TASK_TEXT`, `TASK_PAYLOAD` (JSON). Ví dụ email qua Mail.app: `osascript -e 'tell application "Mail" to send (make new outgoing message with properties {subject:"AI runner", content:(system attribute "TASK_TEXT"), visible:false})'` (cần thêm người nhận), hoặc `curl` tới API SMS người dùng đang có. AI viết lệnh, người dùng tự điền tài khoản.

## Báo cho agent khác

### file (hộp thư sự kiện, không tốn token khi chờ)

`{"type": "file", "path": "~/.claude/task-runs/events.jsonl", "events": ["all"]}`. Một session Claude khác đang mở (người duyệt code, agent điều phối, session ở project khác) theo dõi file bằng tool Monitor, ví dụ điều kiện chờ `tail -n0 -F ~/.claude/task-runs/events.jsonl` có dòng mới, rồi đọc dòng cuối và xử lý: review diff của việc vừa xong, trả lời câu hỏi của việc `[!]` trong plan, hoặc chuyển tiếp bằng SendMessage tới session khác (ListAgents để xem tên).

### agent (mở một agent headless mới)

`{"type": "agent", "cwd": "<thư mục project của agent kia>", "events": ["run_finished"], "prompt": "<việc agent kia phải làm>"}`: runner chạy nền `claude -p "<prompt + payload>"` trong thư mục đó, log ở `~/.claude/task-runs/agent-handoff.log`. Ví dụ: runner backend xong thì agent của project frontend cập nhật client theo API mới, hoặc một agent review chạy `/code-review` trên diff. Mỗi lần gọi là một session tính tiền: chỉ gắn với sự kiện thưa (`run_finished`, `task_blocked`), không gắn `task_started` / `all`.

### command tới hệ thống agent riêng

Agent khác có API / hàng đợi (webhook n8n, Redis, server MCP...) thì dùng `webhook` `"format": "json"` hoặc `command`.
