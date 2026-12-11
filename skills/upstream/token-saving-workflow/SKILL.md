---
name: token-saving-workflow
description: Tổ chức một tính năng lớn thành các việc nhỏ để AI làm tiết kiệm token, rút ra từ một plan thật kéo dài hàng chục session - (1) lập plan chia nhỏ bước thực hiện và bước kiểm thử kèm hàng đợi việc dạng checkbox, (2) dựng khung bằng generator / script sinh code, chưa test, (3) làm từng việc nhỏ chưa test, mỗi việc chạy trong một session claude mới do script Python `run_tasks.py` tự mở (context sạch, plan là bộ nhớ duy nhất), (4) AI tự test theo từng giai đoạn trong specs, tự sửa và chỉ chạy lại case liên quan; thông báo cho người dùng (desktop, ntfy, Telegram, Slack/Discord, webhook, lệnh tuỳ ý) hoặc cho agent khác (hộp thư sự kiện, mở agent headless) khi việc xong / bị chặn / hết hàng đợi qua `notify.py`. Dùng khi người dùng yêu cầu "tổ chức công việc tiết kiệm token", "chia plan thành việc nhỏ", "chạy tự động từng bước của plan", "mỗi việc một thread/session mới", "AI tự làm hết plan rồi tự test", "báo cho tôi khi xong", "báo cho agent khác", hoặc bắt đầu một tính năng kéo dài nhiều session.
---

# Quy trình tiết kiệm token: plan -> khung -> từng việc -> tự test

Rút ra từ một plan thật (25 bước code, 10 giai đoạn test, ghi chú theo bước). Chi phí ≈ số lần gọi × độ lớn context, nên quy trình này giữ mỗi session nhỏ: một việc, một session, plan là bộ nhớ. Mỗi session: dùng generator thay vì viết tay, gộp các lệnh đọc vào một lệnh Bash, gộp sửa cơ học vào một script, đọc hẹp bằng `grep -n` rồi khoảng dòng, không đọc lại file sinh ra.

## Giai đoạn 1: lập plan (làm cùng người dùng, trong session tương tác)

1. Viết `docs/plans/plan-<tính năng>.md` theo `references/plan-template.md` (đọc mục lục bằng `grep -n '^#'`, không chép nội dung plan mẫu). Một dòng mỗi đoạn, không hard wrap, viết bằng ngôn ngữ người dùng.
2. Hỏi người dùng mọi quyết định thuộc về họ (phạm vi, mặc định, dữ liệu cũ) trước khi ghi vào "Quyết định đã chốt". Plan phải đủ để một session mới làm được mà không cần chat cũ.
3. Các bước thực hiện: trước là các bước dựng khung (làm một lần cho mọi bảng / màn), sau là các bước nghiệp vụ, mỗi bước vừa một session; bước lớn thì tách `B6.1`, `B6.2`.
4. Kiểm thử là specs: mỗi giai đoạn `T0..Tn` có phạm vi (bước nào), từng case đánh số `T3.1` với thao tác và kết quả mong đợi, điều kiện "đạt khi". T0 luôn là build + chạy SQL + khởi động.
5. Mục "Hàng đợi việc": mỗi việc một dòng, đúng định dạng runner đọc được:
   - `- [ ] <ID> | <kind> | <mô tả ngắn>, ref: mục ...`
   - `kind`: `scaffold` (dựng khung), `code` (nghiệp vụ), `test` (một giai đoạn test), `fix` (sửa lỗi đã ghi).
   - Trạng thái: `[ ]` chưa làm, `[~]` đang chạy, `[x]` xong, `[!]` bị chặn (lý do ở ghi chú).
   - Thứ tự dòng là thứ tự làm; đặt việc test ngay sau nhóm bước nó kiểm (vd `T2` sau `B5`) để lỗi lộ sớm.
6. Mục "Ghi chú khi làm" để trống; mỗi việc xong thêm `### <ID> (YYYY-MM-DD): <trạng thái>`.

## Giai đoạn 2: dựng khung (chưa test)

- Ưu tiên generator có sẵn của project (skill `.claude/skills/<project>-gen-*`, script sinh code, công cụ scaffold của framework).
- Phần lặp lại nhiều lần mà chưa có generator: viết script sinh (spec JSON + Python) vào skill của project để dùng lại; dùng một lần thì để ở scratchpad. Ghi vào plan script nằm đâu, sửa sau bằng cách nào.
- Không đọc lại file sinh ra trừ khi phải sửa. Không build, không test: lỗi khung sẽ lộ ở giai đoạn T0/T2.

## Giai đoạn 3: làm từng việc, mỗi việc một session mới

Claude không tự `/clear` được trong một session, nên dùng runner mở một tiến trình `claude -p` mới cho mỗi việc (thread mới, context chỉ gồm prompt + những gì nó tự đọc từ plan):

```bash
R=~/.claude/skills/token-saving-workflow/scripts/run_tasks.py
python3 $R docs/plans/plan-x.md --list                      # xem hàng đợi
python3 $R docs/plans/plan-x.md --dry-run                   # in prompt của việc kế tiếp
python3 $R docs/plans/plan-x.md                             # làm 1 việc kế tiếp
python3 $R docs/plans/plan-x.md --max-tasks 5 --max-cost 20 # làm tới 5 việc, dừng khi quá $20
python3 $R docs/plans/plan-x.md --only B6 B7 --kind code    # lọc theo ID / kind
python3 $R docs/plans/plan-x.md --kind test --max-tasks 3   # chỉ chạy các giai đoạn test
python3 $R docs/plans/plan-x.md --retry-failed              # chạy lại việc [!] sau khi đã trả lời
python3 $R docs/plans/plan-x.md --reset-running             # việc [~] bị ngắt giữa chừng -> [ ]
```

Runner làm gì:
- Chọn dòng `[ ]` đầu tiên khớp bộ lọc, đánh `[~]`, gọi `claude -p "<prompt>" --output-format json --permission-mode acceptEdits`.
- Prompt bảo session đọc hẹp plan (mục lục, trạng thái, quyết định, mục ref, ghi chú liên quan), chỉ làm việc đó, rồi tự đánh `[x]` + ghi chú, hoặc `[!]` + lý do / câu hỏi; việc mới phát hiện thì thêm dòng vào hàng đợi, không tự làm. Việc `scaffold` / `code` không build, không test.
- Sau mỗi việc đọc lại plan: còn `[~]` (session không đánh dấu, lỗi, timeout) thì đổi `[!]` và ghi chú. Gặp `[!]` thì dừng (trừ `--skip-failed`), vì việc sau thường phụ thuộc việc trước.
- Ghi chi phí, số turn, thời gian, `session_id` từng việc vào `~/.claude/task-runs/<plan>.jsonl` (xem lại session: `claude --resume <session_id>`).

Quyền: chế độ headless không hỏi được người dùng, lệnh Bash chưa cho phép sẽ bị từ chối. Cho phép trước trong `.claude/settings.json` của project (mục `permissions.allow`), hoặc truyền `--claude-arg=--allowedTools --claude-arg="Bash(mvn:*) Bash(python3:*)"`, hoặc `--permission-mode` khác nếu người dùng chọn. Chạy runner trong thư mục gốc project để session đọc đúng CLAUDE.md / AGENTS.md / skill của project. Không chạy song song hai runner trên cùng plan.

Thông báo: runner gửi sự kiện `task_started`, `task_done`, `task_blocked`, `run_finished`, `cost_limit` qua các kênh trong `~/.claude/task-runs/notify.json` (`--notify-config` để đổi file, `--no-notify` để tắt). Chưa có file thì không gửi gì. Xem mục "Kết nối thông báo" bên dưới.

Khi người dùng muốn làm thủ công trong session tương tác: làm đúng một việc, đánh dấu + ghi chú, rồi đề nghị `/clear` và "tiếp tục việc kế tiếp của plan-x".

## Kết nối thông báo (trước lần chạy runner đầu tiên)

Runner chạy lâu và dừng khi có việc `[!]`, nên người dùng cần biết lúc đó. Nếu `notify.py --show` chưa in kênh nào, hỏi người dùng (AskUserQuestion, cho chọn nhiều) muốn nhận thông báo qua đâu: máy Mac (desktop), điện thoại (ntfy hoặc Telegram), kênh chat của nhóm (Slack / Discord / Google Chat), báo cho agent khác, hoặc cách khác (email, SMS, hệ thống riêng -> `command` / `webhook`). Hỏi thêm sự kiện nào cần báo (mặc định chỉ khi bị chặn, hết hàng đợi, vượt chi phí) và có được gửi mô tả việc ra dịch vụ ngoài không (mặc định không, `detail: short`).

Rồi đọc `references/notify-setup.md` phần kênh đã chọn và hướng dẫn người dùng từng bước: phần nào người dùng phải tự làm (cài app, tạo bot, tạo webhook, cấp quyền macOS) thì nói rõ bấm gì; phần AI làm được (tạo topic ngẫu nhiên, lấy chat id, viết `notify.json`, dòng `export` cho `~/.zshrc`) thì AI làm. Token / URL bí mật để trong biến môi trường (`token_env`, `url_env`, `chat_id_env`), không ghi vào plan, repo hay câu trả lời. Cuối cùng `notify.py --test` và hỏi người dùng đã nhận chưa; chưa nhận thì xem stderr và sửa.

Báo cho agent khác: kênh `file` (hộp thư `events.jsonl`, một session khác theo dõi bằng Monitor rồi xử lý hoặc chuyển tiếp bằng SendMessage) không tốn token khi chờ; kênh `agent` mở một `claude -p` mới trong thư mục của agent kia, tốn tiền mỗi lần nên chỉ gắn với `run_finished` / `task_blocked`.

```bash
N=~/.claude/skills/token-saving-workflow/scripts/notify.py
python3 $N --show                                    # kênh đã cấu hình (ẩn bí mật)
python3 $N --test                                    # gửi thử tới mọi kênh
python3 $N --event task_blocked --text "thử báo chặn" # thử một sự kiện cụ thể
```

## Giai đoạn 4: AI tự test theo specs và tự sửa

Việc `test` là một giai đoạn `Tn`. Người dùng đã cho phép build / chạy app / chạy test trong việc này (khác việc `code`). Session làm:
1. Đọc các case của `Tn` trong mục "Kiểm thử" và ghi chú các bước trong phạm vi.
2. Chuẩn bị môi trường và dữ liệu test (tiền tố riêng, giữ hoặc dọn theo quy ước plan); khởi động server và chạy e2e giao diện bằng skill / script của project nếu có.
3. Chạy từng case, ghi PASS/FAIL. Case FAIL: đọc log / code tìm nguyên nhân (không `git stash`), sửa, chỉ chạy lại case đó và các case cùng đường code; tối đa `--max-fix` lần (mặc định 3) mỗi case.
4. Tất cả đạt: `[x]` và ghi `Kiểm thử Tn: đạt x/y`, lỗi đã sửa (file, nguyên nhân). Còn case không qua: `[!]` kèm case, lỗi, đã thử gì; lỗi cần sửa lớn thì thêm dòng `fix` vào hàng đợi.
5. Lưu bộ test vào repo nếu plan yêu cầu, để lần sau chạy lại chỉ case liên quan.

## Quy tắc

- Plan là nguồn sự thật duy nhất: quyết định đổi thì sửa mục quyết định và các bước bị ảnh hưởng, không chỉ thêm ghi chú. Cập nhật dòng trạng thái đầu plan khi xong một nhóm bước.
- Đánh dấu trung thực: code chưa build / test thì ghi "xong phần code, chưa build/test"; không đánh `[x]` cho case test chưa chạy thật.
- Việc quá lớn cho một session (ghi chú dài, nhiều module) thì tách thành `B6.1`, `B6.2` ngay trong hàng đợi.
- Không commit trừ khi người dùng yêu cầu; người dùng xem diff giữa các việc nếu muốn.
- Khi người dùng hỏi tổng chi phí: cộng `cost_usd` trong file jsonl của runner, so theo từng loại việc.
