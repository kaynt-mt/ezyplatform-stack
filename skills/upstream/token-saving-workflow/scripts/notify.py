#!/usr/bin/env python3
import argparse
import datetime
import json
import os
import subprocess
import sys
import urllib.request

DEFAULT_CONFIG = os.path.expanduser('~/.claude/task-runs/notify.json')
DEFAULT_EVENTS = ['task_blocked', 'run_finished', 'cost_limit']
ALL_EVENTS = ['task_started', 'task_done', 'task_blocked', 'run_finished', 'cost_limit', 'test']
ICONS = {'task_started': '▶️', 'task_done': '✅', 'task_blocked': '⛔', 'run_finished': '🏁', 'cost_limit': '💸', 'test': '🔔'}


def load_config(path=None):
    path = os.path.expanduser(path or os.environ.get('TASK_NOTIFY_CONFIG') or DEFAULT_CONFIG)
    if not os.path.exists(path):
        return {'channels': []}
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def secret(ch, key):
    if ch.get(key + '_env'):
        return os.environ.get(ch[key + '_env'], '')
    return ch.get(key, '')


def message(payload, detail):
    icon = ICONS.get(payload['event'], '')
    plan = os.path.splitext(os.path.basename(payload.get('plan', '')))[0]
    head = '%s [%s] %s' % (icon, plan, payload['event'])
    if payload.get('task'):
        head += ' %s' % payload['task']
    parts = [head]
    if payload.get('cost_usd') is not None:
        parts.append('$%.2f (tổng $%.2f)' % (payload.get('cost_usd') or 0, payload.get('total_cost_usd') or 0))
    if detail == 'full':
        if payload.get('desc'):
            parts.append(payload['desc'])
        if payload.get('note'):
            parts.append(payload['note'][:600])
    if payload.get('session_id'):
        parts.append('session ' + payload['session_id'])
    return '\n'.join(parts)


def post(url, data, headers=None, timeout=15):
    body = data if isinstance(data, bytes) else json.dumps(data).encode('utf-8')
    h = {'Content-Type': 'application/json'}
    h.update(headers or {})
    req = urllib.request.Request(url, data=body, headers=h, method='POST')
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status


def send_channel(ch, payload):
    t = ch['type']
    text = message(payload, ch.get('detail', 'short'))
    title = 'AI task runner'
    if t == 'desktop':
        safe = text.replace('\\', '\\\\').replace('"', '\\"')
        subprocess.run(['osascript', '-e', 'display notification "%s" with title "%s" sound name "Glass"' % (safe, title)], check=False)
    elif t == 'ntfy':
        headers = {'Title': title.encode('utf-8').decode('latin-1', 'ignore'), 'Content-Type': 'text/plain; charset=utf-8'}
        if payload['event'] in ('task_blocked', 'cost_limit'):
            headers['Priority'] = 'high'
        token = secret(ch, 'token')
        if token:
            headers['Authorization'] = 'Bearer ' + token
        post(secret(ch, 'url'), text.encode('utf-8'), headers)
    elif t == 'telegram':
        post('https://api.telegram.org/bot%s/sendMessage' % secret(ch, 'token'), {'chat_id': secret(ch, 'chat_id'), 'text': text})
    elif t == 'webhook':
        fmt = ch.get('format', 'json')
        data = {'text': text} if fmt == 'slack' else {'content': text} if fmt == 'discord' else dict(payload, text=text)
        post(secret(ch, 'url'), data)
    elif t == 'file':
        path = os.path.expanduser(ch.get('path', '~/.claude/task-runs/events.jsonl'))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'a', encoding='utf-8') as f:
            f.write(json.dumps(dict(payload, text=text), ensure_ascii=False) + '\n')
    elif t == 'command':
        env = dict(os.environ, TASK_EVENT=payload['event'], TASK_TEXT=text, TASK_PAYLOAD=json.dumps(payload, ensure_ascii=False))
        subprocess.run(ch['command'], shell=True, env=env, check=False, timeout=60)
    elif t == 'agent':
        prompt = ch.get('prompt', 'Sự kiện từ runner của agent khác. Đọc payload và xử lý theo hướng dẫn của project này.')
        prompt += '\n\nPayload:\n' + json.dumps(payload, ensure_ascii=False, indent=2)
        cmd = [ch.get('claude', 'claude'), '-p', prompt, '--permission-mode', ch.get('permission_mode', 'acceptEdits')]
        log = open(os.path.expanduser(ch.get('log', '~/.claude/task-runs/agent-handoff.log')), 'a')
        subprocess.Popen(cmd, cwd=os.path.expanduser(ch.get('cwd', '.')), stdout=log, stderr=log, start_new_session=True)
    else:
        raise ValueError('kênh không hỗ trợ: ' + t)


def notify(event, payload=None, config_path=None):
    payload = dict(payload or {}, event=event, time=datetime.datetime.now().isoformat(timespec='seconds'))
    errors = []
    for ch in load_config(config_path).get('channels', []):
        if ch.get('disabled'):
            continue
        events = ch.get('events', DEFAULT_EVENTS)
        if event != 'test' and event not in events and 'all' not in events:
            continue
        try:
            send_channel(ch, payload)
        except Exception as e:
            errors.append('%s: %s' % (ch.get('name', ch['type']), e))
    for e in errors:
        print('notify lỗi ' + e, file=sys.stderr)
    return errors


def main():
    ap = argparse.ArgumentParser(description='Gửi thông báo của runner qua các kênh trong file cấu hình.')
    ap.add_argument('--config', help='mặc định $TASK_NOTIFY_CONFIG hoặc ' + DEFAULT_CONFIG)
    ap.add_argument('--test', action='store_true', help='gửi thông báo thử tới mọi kênh')
    ap.add_argument('--show', action='store_true', help='in các kênh đã cấu hình (ẩn bí mật)')
    ap.add_argument('--event', choices=ALL_EVENTS)
    ap.add_argument('--text', default='')
    args = ap.parse_args()
    cfg = load_config(args.config)
    if args.show:
        for ch in cfg.get('channels', []):
            hidden = {k: ('***' if k in ('token', 'url', 'chat_id') else v) for k, v in ch.items()}
            print(json.dumps(hidden, ensure_ascii=False))
        return 0
    if args.test or args.event:
        errs = notify(args.event or 'test', {'plan': 'notify-test', 'note': args.text or 'Kết nối thông báo hoạt động.'}, args.config)
        print('Đã gửi tới %d kênh, %d lỗi.' % (len(cfg.get('channels', [])), len(errs)))
        return 1 if errs else 0
    ap.print_help()
    return 0


if __name__ == '__main__':
    sys.exit(main())
