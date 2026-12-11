#!/usr/bin/env python3
import argparse
import datetime
import json
import os
import re
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from notify import notify  # noqa: E402

TASK_RE = re.compile(r'^- \[( |x|~|!)\] (\S+) \| (scaffold|code|test|fix) \| (.+)$')

PROMPT_COMMON = """Bạn đang chạy tự động trong một session mới (headless), chỉ làm MỘT việc trong plan rồi dừng.

Plan: {plan}
Việc: {task_id} ({kind}) - {desc}

Cách đọc plan (tiết kiệm token, không đọc cả file nếu không cần):
1. `grep -n '^#' {plan}` để lấy mục lục; đọc dòng trạng thái đầu file, mục "Quyết định", các mục mà việc này tham chiếu (ref) và các ghi chú liên quan trong mục "Ghi chú khi làm".
2. Không đọc lại chat cũ (không có), plan là nguồn duy nhất.
3. Tiết kiệm token: dùng generator/script có sẵn, gộp đọc vào một lệnh Bash, gộp sửa cơ học vào một script Python, đọc hẹp bằng grep + khoảng dòng.

Khi kết thúc:
- Thành công: trong plan đổi đúng dòng `- [~] {task_id} |` thành `- [x] {task_id} |`, rồi thêm `### {task_id} ({today}): <trạng thái>` vào cuối mục "Ghi chú khi làm" với: file/lớp đã thêm hoặc sửa, lựa chọn không hiển nhiên, điều việc sau cần biết. Ngắn gọn.
- Bị chặn (thiếu quyết định của người dùng, lỗi không tự sửa được, vượt phạm vi): đổi thành `- [!] {task_id} |`, ghi lý do và câu hỏi cụ thể vào mục "Ghi chú khi làm". Không đoán quyết định thuộc về người dùng.
- Cập nhật dòng `Trạng thái:` đầu plan nếu nó không còn đúng (một dòng, ngắn).
- Hành vi đổi theo quyết định / việc này (giá trị mong đợi, quy tắc) thì sửa luôn specs trong mục "Kiểm thử" của plan và test cũ bị ảnh hưởng, để plan và code khớp nhau.
- Lỗi nhỏ phát hiện được (vài dòng, rõ ràng trái một quyết định trong plan): sửa luôn trong việc này và ghi vào ghi chú; mở một session mới tốn hơn bản thân việc sửa. Chỉ thêm dòng `- [ ] <ID mới> | <scaffold|code|test|fix> | <mô tả>` ngay sau việc hiện tại khi việc mới lớn, khác phạm vi hoặc cần build / chạy test mà việc này không được phép.
- Không làm việc khác trong hàng đợi. Không commit. Câu trả lời cuối chỉ 1-3 dòng.
"""

PROMPT_KIND = {
    'scaffold': """Đây là việc dựng khung: sinh code khung bằng generator có sẵn của project; nếu chưa có và phải lặp lại nhiều lần thì viết script sinh (spec JSON + Python) trong skill của project (`.claude/skills/<project>-gen-*`) hoặc scratchpad nếu chỉ dùng một lần. Không đọc lại file sinh ra nếu không phải sửa. KHÔNG build, KHÔNG chạy app, KHÔNG test.""",
    'code': """Đây là việc code nghiệp vụ: viết code theo plan. KHÔNG build, KHÔNG chạy app, KHÔNG test (việc test có dòng riêng). Chỉ được chạy kiểm tra tĩnh nhẹ (độ dài dòng, header license, grep tham chiếu).""",
    'test': """Đây là việc kiểm thử. Người dùng đã cho phép build, chạy server/app và chạy test trong việc này.
Quy trình: đọc các case của giai đoạn trong mục "Kiểm thử" (specs) -> chuẩn bị môi trường/dữ liệu -> chạy từng case, ghi PASS/FAIL -> case FAIL: tìm nguyên nhân bằng cách đọc code/log, sửa, chỉ chạy lại case đã sửa và các case cùng đường code -> lặp tối đa {max_fix} lần mỗi case.
Không dùng git stash. Lưu bộ test vào repo nếu plan yêu cầu. Chỉ đánh [x] khi mọi case đã chạy thật và đạt; ghi kết quả `đạt x/y`, lỗi đã sửa (file, nguyên nhân). Còn case không qua sau {max_fix} lần thì đánh [!] kèm case, lỗi, đã thử gì.""",
    'fix': """Đây là việc sửa lỗi đã ghi trong plan. Sửa theo nguyên nhân, rồi chỉ chạy lại các case liên quan (người dùng cho phép build/chạy test cho các case này). Ghi nguyên nhân và cách sửa.""",
}


def read_lines(path):
    with open(path, encoding='utf-8') as f:
        return f.read().split('\n')


def write_lines(path, lines):
    with open(path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))


def parse_tasks(lines):
    tasks = []
    for i, line in enumerate(lines):
        m = TASK_RE.match(line)
        if m:
            tasks.append({'line': i, 'state': m.group(1), 'id': m.group(2), 'kind': m.group(3), 'desc': m.group(4)})
    return tasks


def set_state(path, task_id, state):
    lines = read_lines(path)
    for t in parse_tasks(lines):
        if t['id'] == task_id:
            lines[t['line']] = re.sub(r'^- \[.\]', '- [%s]' % state, lines[t['line']], count=1)
            write_lines(path, lines)
            return True
    return False


def append_note(path, text):
    lines = read_lines(path)
    while lines and lines[-1] == '':
        lines.pop()
    lines += ['', text, '']
    write_lines(path, lines)


def pick(tasks, args):
    for t in tasks:
        if args.only and not any(t['id'].startswith(p) for p in args.only):
            continue
        if args.kind and t['kind'] not in args.kind:
            continue
        if t['state'] == '!' and not args.retry_failed:
            if args.skip_failed:
                continue
            return None, t
        if t['state'] == '~':
            return None, t
        if t['state'] in (' ', '!'):
            return t, None
    return None, None


def build_prompt(plan, t, args):
    today = datetime.date.today().isoformat()
    p = PROMPT_COMMON.format(plan=plan, task_id=t['id'], kind=t['kind'], desc=t['desc'], today=today)
    p += '\n' + PROMPT_KIND[t['kind']].format(max_fix=args.max_fix)
    if args.extra:
        p += '\n\nYêu cầu thêm của người dùng: ' + args.extra
    return p


def run_claude(prompt, args):
    cmd = [args.claude, '-p', prompt, '--output-format', 'json', '--permission-mode', args.permission_mode]
    if args.model:
        cmd += ['--model', args.model]
    if args.max_turns:
        cmd += ['--max-turns', str(args.max_turns)]
    for a in args.claude_arg or []:
        cmd.append(a)
    start = time.time()
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=args.timeout)
    data = {}
    try:
        data = json.loads(proc.stdout.strip().splitlines()[-1]) if proc.stdout.strip() else {}
    except (ValueError, IndexError):
        data = {'result': proc.stdout[-2000:]}
    data['exit_code'] = proc.returncode
    data['seconds'] = round(time.time() - start)
    if proc.returncode != 0 and proc.stderr:
        data['stderr'] = proc.stderr[-2000:]
    return data


def main():
    ap = argparse.ArgumentParser(description='Chạy lần lượt các việc trong hàng đợi của plan, mỗi việc một session claude mới.')
    ap.add_argument('plan', help='đường dẫn plan, vd docs/plans/plan-feature.md')
    ap.add_argument('--list', action='store_true', help='chỉ liệt kê hàng đợi')
    ap.add_argument('--dry-run', action='store_true', help='in prompt của việc kế tiếp, không chạy')
    ap.add_argument('--max-tasks', type=int, default=1, help='số việc tối đa trong lần chạy này (mặc định 1)')
    ap.add_argument('--max-cost', type=float, default=0, help='dừng khi tổng chi phí USD vượt mức này (0 = không giới hạn)')
    ap.add_argument('--only', nargs='*', help='chỉ các việc có ID bắt đầu bằng các tiền tố này, vd B6 T3')
    ap.add_argument('--kind', nargs='*', choices=['scaffold', 'code', 'test', 'fix'])
    ap.add_argument('--retry-failed', action='store_true', help='chạy lại việc [!]')
    ap.add_argument('--skip-failed', action='store_true', help='bỏ qua việc [!] thay vì dừng')
    ap.add_argument('--reset-running', action='store_true', help='đổi việc [~] (bị ngắt giữa chừng) về [ ]')
    ap.add_argument('--max-fix', type=int, default=3, help='số lần sửa tối đa mỗi case khi test')
    ap.add_argument('--model')
    ap.add_argument('--max-turns', type=int, default=0)
    ap.add_argument('--timeout', type=int, default=3600, help='giây tối đa cho một việc')
    ap.add_argument('--permission-mode', default='acceptEdits')
    ap.add_argument('--claude', default='claude')
    ap.add_argument('--claude-arg', action='append', help='tham số thêm cho claude, lặp lại được, vd --claude-arg=--allowedTools --claude-arg="Bash(mvn:*)"')
    ap.add_argument('--extra', help='câu dặn thêm gắn vào prompt mọi việc')
    ap.add_argument('--log', help='file jsonl ghi kết quả từng lần chạy')
    ap.add_argument('--notify-config', help='file cấu hình thông báo (mặc định ~/.claude/task-runs/notify.json)')
    ap.add_argument('--no-notify', action='store_true', help='tắt thông báo')
    args = ap.parse_args()

    plan = os.path.relpath(os.path.abspath(args.plan))
    log = args.log or os.path.expanduser('~/.claude/task-runs/%s.jsonl' % os.path.splitext(os.path.basename(plan))[0])
    os.makedirs(os.path.dirname(log), exist_ok=True)

    if args.reset_running:
        for t in parse_tasks(read_lines(plan)):
            if t['state'] == '~':
                set_state(plan, t['id'], ' ')
                print('reset', t['id'])

    if args.list:
        for t in parse_tasks(read_lines(plan)):
            print('[%s] %-8s %-8s %s' % (t['state'], t['id'], t['kind'], t['desc'][:100]))
        return 0

    total_cost = 0.0
    done = 0

    def emit(event, **kw):
        if not args.no_notify and not args.dry_run:
            notify(event, dict(kw, plan=plan, total_cost_usd=total_cost, tasks_done=done), args.notify_config)

    while done < args.max_tasks:
        t, blocker = pick(parse_tasks(read_lines(plan)), args)
        if blocker:
            print('Dừng: %s đang [%s]. Xem ghi chú trong plan, sửa/trả lời rồi chạy lại (--retry-failed / --reset-running / --skip-failed).' % (blocker['id'], blocker['state']))
            emit('task_blocked', task=blocker['id'], kind=blocker['kind'], desc=blocker['desc'], note='Việc đang bị chặn từ trước, runner không chạy tiếp.')
            return 2
        if not t:
            print('Hết việc phù hợp trong hàng đợi.')
            emit('run_finished', note='Hết việc phù hợp trong hàng đợi.')
            return 0
        prompt = build_prompt(plan, t, args)
        if args.dry_run:
            print(prompt)
            return 0
        print('=> %s (%s): %s' % (t['id'], t['kind'], t['desc'][:100]), flush=True)
        set_state(plan, t['id'], '~')
        emit('task_started', task=t['id'], kind=t['kind'], desc=t['desc'])
        try:
            data = run_claude(prompt, args)
        except subprocess.TimeoutExpired:
            data = {'exit_code': -1, 'result': 'timeout'}
        cost = float(data.get('total_cost_usd') or 0)
        total_cost += cost
        after = {x['id']: x for x in parse_tasks(read_lines(plan))}.get(t['id'])
        state = after['state'] if after else '?'
        if state == '~':
            set_state(plan, t['id'], '!')
            append_note(plan, '### %s (%s): runner đánh [!]\n\n- Session kết thúc mà không đánh dấu việc (exit %s). Kết quả cuối: %s' % (
                t['id'], datetime.date.today().isoformat(), data.get('exit_code'), str(data.get('result', ''))[:500].replace('\n', ' ')))
            state = '!'
        rec = {'time': datetime.datetime.now().isoformat(timespec='seconds'), 'task': t['id'], 'kind': t['kind'], 'state': state,
               'cost_usd': cost, 'turns': data.get('num_turns'), 'seconds': data.get('seconds'), 'session_id': data.get('session_id'),
               'exit_code': data.get('exit_code'), 'result': str(data.get('result', ''))[:1000]}
        with open(log, 'a', encoding='utf-8') as f:
            f.write(json.dumps(rec, ensure_ascii=False) + '\n')
        print('   [%s] $%.2f, %s turns, %ss, session %s' % (state, cost, rec['turns'], rec['seconds'], rec['session_id']), flush=True)
        done += 1
        info = dict(task=t['id'], kind=t['kind'], desc=t['desc'], state=state, cost_usd=cost, session_id=rec['session_id'], note=rec['result'])
        if state == '!':
            print('Dừng vì %s bị chặn. Tổng $%.2f.' % (t['id'], total_cost))
            emit('task_blocked', **info)
            return 2
        emit('task_done', **info)
        if args.max_cost and total_cost >= args.max_cost:
            print('Dừng vì đạt giới hạn chi phí $%.2f.' % total_cost)
            emit('cost_limit', note='Đạt giới hạn $%.2f sau %d việc.' % (total_cost, done))
            return 0
    print('Xong %d việc, tổng $%.2f. Log: %s' % (done, total_cost, log))
    emit('run_finished', note='Xong %d việc trong lần chạy này.' % done)
    return 0


if __name__ == '__main__':
    sys.exit(main())
