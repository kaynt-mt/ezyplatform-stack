import argparse
import importlib.util
import json
import os
import re
import smtplib
import ssl
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request


def find_ezylogin():
    here = os.path.dirname(os.path.abspath(__file__))
    candidates = [os.environ.get('EZYLOGIN_PY')]
    roots = [os.path.join(here, '..', '..')]
    for home_dir in ('.claude/skills', '.agents/skills', '.codex/skills', '.cursor/skills', '.gemini/skills'):
        roots.append(os.path.join(os.path.expanduser('~'), home_dir))
    for root in roots:
        for name in ('ezyplatform-ezylogin-cli-login', 'ezylogin-cli'):
            candidates.append(os.path.join(root, name, 'scripts', 'ezylogin.py'))
    for c in candidates:
        if c and os.path.isfile(c):
            return os.path.abspath(c)
    print('ERROR: ezylogin.py not found. Install the "EzyPlatform EzyLogin CLI Login" skill '
          '(folder ezyplatform-ezylogin-cli-login next to this skill) or set EZYLOGIN_PY=/path/to/ezylogin.py.',
          file=sys.stderr)
    sys.exit(4)


EZYLOGIN = find_ezylogin()


def call(base_url, method, path, body=None):
    cmd = [sys.executable, '-I', EZYLOGIN, 'call', method, path, '--base-url', base_url]
    tmp = None
    try:
        if body is not None:
            fd, tmp = tempfile.mkstemp(suffix='.json')
            with os.fdopen(fd, 'w') as w:
                json.dump(body, w)
            cmd += ['--json-file', tmp]
        r = subprocess.run(cmd, capture_output=True, text=True)
    finally:
        if tmp:
            os.remove(tmp)
    out = r.stdout or ''
    first = out.splitlines()[0] if out else 'no output'
    m = re.match(r'HTTP (\d+)', first)
    status = int(m.group(1)) if m else 0
    rest = out[len(first):].strip()
    data = None
    if rest[:1] in ('{', '['):
        try:
            data = json.loads(rest)
        except ValueError:
            data = None
    return status, data, rest


def get_page(base_url, path):
    spec = importlib.util.spec_from_file_location('ezylogin', EZYLOGIN)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    base = base_url.rstrip('/')
    token = module.load_token(base)
    if not token:
        sys.exit('not logged in to %s: run ezylogin.py login --base-url %s' % (base, base))
    req = urllib.request.Request(base + path, headers={'Authorization': 'Bearer ' + token})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return r.status, r.read().decode('utf-8', 'replace')
    except urllib.error.HTTPError as e:
        return e.code, ''


def page_value(html, field_id):
    m = re.search(r'id="%s"[^>]*?value="([^"]*)"' % re.escape(field_id), html, re.S)
    return m.group(1) if m else None


def default_service(html):
    text = re.sub(r'<script.*?</script>', '', html, flags=re.S)
    text = re.sub(r'<[^>]+>', ' ', text)
    text = re.sub(r'\s+', ' ', text)
    m = re.search(r'Name Default Actions (.*?)(Dark Mode|Copyright|$)', text)
    if not m:
        return None
    for row in re.finditer(r'\d+ (.+?) (Yes|Set As)', m.group(1)):
        if row.group(2) == 'Yes':
            return row.group(1).strip()
    return None


def cmd_status(a):
    s, html = get_page(a.base_url, '/ezymail/settings')
    if s != 200 or 'defaultSender' not in html:
        sys.exit('ezymail settings page not readable (HTTP %s): is the ezymail plugin installed and active?' % s)
    print('default delivery service:', default_service(html) or 'unknown')
    print('default sender:', page_value(html, 'defaultSender'), '/', page_value(html, 'defaultSenderName'))
    s, html = get_page(a.base_url, '/ezymail/settings/mail-delivery-services/SMTP')
    print('smtp host:', page_value(html, 'mailHost'), 'port:', page_value(html, 'mailPort'),
          'username:', page_value(html, 'mailUsername'))


def cmd_setup(a):
    s, html = get_page(a.base_url, '/ezymail/settings')
    current = default_service(html)
    print('default delivery service now:', current or 'unknown')
    if current == 'SMTP' and not a.replace_default:
        sys.exit('SMTP is the default service: saving replaces the settings the site uses now. '
                 'Ask the user, then run again with --replace-default.')
    s, data, text = call(a.base_url, 'POST', '/mail-server/api/v1/app-passwords', {'name': a.app_password_name})
    password = (data or {}).get('password') if isinstance(data, dict) else None
    if s != 200 or not password:
        sys.exit('create app password failed: HTTP %s %s' % (s, text[:300]))
    print('app password "%s": created' % a.app_password_name)
    try:
        smtp = smtplib.SMTP(a.host, a.port, timeout=30)
        smtp.starttls(context=ssl.create_default_context())
        smtp.login(a.username, password)
        smtp.quit()
        print('smtp login %s:%s as %s: OK' % (a.host, a.port, a.username))
    except Exception as e:
        print('smtp login failed: %s (delete the app password "%s" in Admin > Mail Server > App passwords)'
              % (e, a.app_password_name))
        sys.exit(2)
    s, _, text = call(a.base_url, 'PUT', '/ezymail/api/v1/settings/mail-delivery-services/smtp', {
        'mailHost': a.host, 'mailPort': a.port, 'mailUsername': a.username, 'mailPassword': password,
        'authenticationEnable': True, 'starttlsEnable': True})
    print('save ezymail smtp: HTTP %s %s' % (s, text[:200]))
    if s >= 400:
        sys.exit(2)
    if a.sender:
        s, _, text = call(a.base_url, 'PUT', '/ezymail/api/v1/settings',
                          {'defaultSender': a.sender, 'defaultSenderName': a.sender_name or ''})
        print('default sender %s: HTTP %s %s' % (a.sender, s, text[:200]))
    if a.test_to:
        s, _, text = call(a.base_url, 'POST', '/ezymail/api/v1/settings/mail-delivery-services/SMTP/send-test-mail', {
            'toEmail': a.test_to, 'mailTitle': 'ezymail SMTP test',
            'mailContent': 'ezymail SMTP test via %s' % a.host})
        print('test mail to %s: HTTP %s %s' % (a.test_to, s, text[:300]))
    if a.set_default:
        s, _, text = call(a.base_url, 'PUT', '/ezymail/api/v1/settings/mail-delivery-services/SMTP/set-as-default')
        print('set SMTP as default: HTTP %s %s' % (s, text[:200]))


def main():
    p = argparse.ArgumentParser(description='Point the ezymail plugin (site mails) at this Mail Server over SMTP 587.')
    sub = p.add_subparsers(dest='cmd', required=True)
    x = sub.add_parser('status', help='default delivery service, default sender, SMTP host/user (read only)')
    x.add_argument('--base-url', required=True)
    x.set_defaults(f=cmd_status)
    x = sub.add_parser('setup', help='app password -> SMTP login test -> save ezymail SMTP (+ sender, test, default)')
    x.add_argument('--base-url', required=True)
    x.add_argument('--host', required=True, help='mail hostname, e.g. mail.example.com')
    x.add_argument('--port', type=int, default=587)
    x.add_argument('--username', required=True, help='mailbox address owned by the signed-in admin')
    x.add_argument('--app-password-name', default='ezymail SMTP')
    x.add_argument('--sender', help='new ezymail default sender (a mailbox this account may send as)')
    x.add_argument('--sender-name')
    x.add_argument('--test-to', help='send the ezymail test mail to this address (prefer an internal mailbox)')
    x.add_argument('--set-default', action='store_true', help='make SMTP the default delivery service')
    x.add_argument('--replace-default', action='store_true', help='allow saving when SMTP is already the default')
    x.set_defaults(f=cmd_setup)
    a = p.parse_args()
    a.f(a)


if __name__ == '__main__':
    main()
