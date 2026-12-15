#!/bin/bash
set -euo pipefail

usage() {
    cat <<'TXT'
Usage: socket_tls.sh --home DIR --mail-host HOST [--cert-name NAME] [--enable-ssl-ports] [--restart] [--dry-run]

Runs ON the EzyPlatform server as root.
  --home DIR          EzyPlatform folder (contains cli.sh, socket/, .runtime/)
  --mail-host HOST    mail hostname, e.g. mail.example.com (A record must point to this server)
  --cert-name NAME    expand this existing Let's Encrypt lineage with HOST instead of creating
                      a new one (use it when the socket keystore already serves other names,
                      e.g. websocket / TCP SSL ports of other plugins)
  --enable-ssl-ports  set active=true for smtps (465) and imaps (993) in
                      socket/plugins/mail-server/mail-server-protocol-settings.xml
  --restart           restart the socket server (bash cli.sh "restart socket")
  --dry-run           print what would change, change nothing
TXT
}

HOME_DIR=""
MAIL_HOST=""
CERT_NAME=""
ENABLE_SSL_PORTS=0
RESTART=0
DRY_RUN=0
while [ $# -gt 0 ]; do
    case "$1" in
        --home) HOME_DIR="$2"; shift 2 ;;
        --mail-host) MAIL_HOST="$2"; shift 2 ;;
        --cert-name) CERT_NAME="$2"; shift 2 ;;
        --enable-ssl-ports) ENABLE_SSL_PORTS=1; shift ;;
        --restart) RESTART=1; shift ;;
        --dry-run) DRY_RUN=1; shift ;;
        -h|--help) usage; exit 0 ;;
        *) echo "unknown argument: $1" >&2; usage; exit 1 ;;
    esac
done
[ -n "$HOME_DIR" ] && [ -n "$MAIL_HOST" ] || { usage; exit 1; }
[ "$(id -u)" = "0" ] || { echo "run as root" >&2; exit 1; }
[ -f "$HOME_DIR/cli.sh" ] && [ -d "$HOME_DIR/socket/settings" ] || { echo "not an EzyPlatform folder: $HOME_DIR" >&2; exit 1; }
command -v certbot >/dev/null || { echo "certbot is not installed (apt install certbot python3-certbot-nginx)" >&2; exit 1; }

SSL_DIR="$HOME_DIR/socket/settings/ssl"
PASS_DIR="$HOME_DIR/socket/settings/mail-ssl"
PROTOCOL_XML="$HOME_DIR/socket/plugins/mail-server/mail-server-protocol-settings.xml"
STAMP="bak-$(date +%Y%m%d%H%M%S)"
LINEAGE="${CERT_NAME:-$MAIL_HOST}"
HOOK="/etc/letsencrypt/renewal-hooks/deploy/ezyplatform-socket-keystore-$(echo "$LINEAGE" | tr '.' '-').sh"

SERVER_IP=$(curl -s -4 -m 10 https://api.ipify.org || true)
HOST_IP=$(getent ahostsv4 "$MAIL_HOST" | awk 'NR==1{print $1}' || true)
echo "server ip: ${SERVER_IP:-unknown}, $MAIL_HOST -> ${HOST_IP:-not resolved}"
if [ -n "$SERVER_IP" ] && [ "$SERVER_IP" != "$HOST_IP" ]; then
    echo "the A record of $MAIL_HOST must point to $SERVER_IP before a certificate can be issued" >&2
    exit 1
fi

DOMAINS=("$MAIL_HOST")
if [ -n "$CERT_NAME" ]; then
    [ -f "/etc/letsencrypt/renewal/$CERT_NAME.conf" ] || { echo "no lineage $CERT_NAME" >&2; exit 1; }
    mapfile -t EXISTING < <(openssl x509 -in "/etc/letsencrypt/live/$CERT_NAME/cert.pem" -noout -ext subjectAltName \
        | tr ',' '\n' | sed -n 's/.*DNS:\(.*\)/\1/p' | tr -d ' ')
    DOMAINS=()
    for d in "${EXISTING[@]}"; do [ "$d" != "$MAIL_HOST" ] && DOMAINS+=("$d"); done
    DOMAINS+=("$MAIL_HOST")
fi
D_ARGS=()
for d in "${DOMAINS[@]}"; do D_ARGS+=(-d "$d"); done

USE_NGINX=0
if command -v nginx >/dev/null && pgrep -x nginx >/dev/null; then USE_NGINX=1; fi

echo "lineage: $LINEAGE"
echo "domains: ${DOMAINS[*]}"
echo "authenticator: $([ $USE_NGINX = 1 ] && echo nginx || echo standalone)"
echo "keystore: $SSL_DIR/ssl-keystore.txt (backup $SSL_DIR.$STAMP)"
echo "renewal hook: $HOOK"
[ $ENABLE_SSL_PORTS = 1 ] && echo "protocol: enable smtps/imaps in $PROTOCOL_XML"
[ $RESTART = 1 ] && echo "restart: socket server"
if [ $DRY_RUN = 1 ]; then echo "dry run, nothing changed"; exit 0; fi

[ -d "$SSL_DIR" ] && cp -a "$SSL_DIR" "$SSL_DIR.$STAMP"
mkdir -p /root/backup
tar czf "/root/backup/letsencrypt-$STAMP.tgz" -C /etc letsencrypt 2>/dev/null || true

if [ $USE_NGINX = 1 ]; then
    tar czf "/root/backup/nginx-$STAMP.tgz" -C /etc nginx
    if ! nginx -T 2>/dev/null | grep -qE "server_name[^;]*[[:space:]]$MAIL_HOST[;[:space:]]"; then
        cat > "/etc/nginx/sites-available/$MAIL_HOST" <<NG
server {
    listen 80;
    server_name $MAIL_HOST;
    return 404;
}
NG
        ln -sf "/etc/nginx/sites-available/$MAIL_HOST" "/etc/nginx/sites-enabled/$MAIL_HOST"
        nginx -t
        systemctl reload nginx
    fi
    certbot certonly --nginx --non-interactive --agree-tos --register-unsafely-without-email \
        --cert-name "$LINEAGE" --expand "${D_ARGS[@]}"
else
    certbot certonly --standalone --non-interactive --agree-tos --register-unsafely-without-email \
        --cert-name "$LINEAGE" --expand "${D_ARGS[@]}"
fi

mkdir -p "$PASS_DIR"
chmod 700 "$PASS_DIR"
if [ ! -s "$PASS_DIR/keystore-password.txt" ]; then
    if [ -s "$SSL_DIR/ssl-keystore-password.txt" ]; then
        tr -d '\n' < "$SSL_DIR/ssl-keystore-password.txt" > "$PASS_DIR/keystore-password.txt"
    else
        openssl rand -hex 16 | tr -d '\n' > "$PASS_DIR/keystore-password.txt"
    fi
fi
chmod 600 "$PASS_DIR/keystore-password.txt"

cat > "$HOOK" <<HK
#!/bin/sh
set -e
LIVE=/etc/letsencrypt/live/$LINEAGE
SSL=$SSL_DIR
PASS=$PASS_DIR/keystore-password.txt
mkdir -p \$SSL
openssl pkcs12 -export -in \$LIVE/fullchain.pem -inkey \$LIVE/privkey.pem -name certificate -out \$SSL/ssl-keystore.tmp -passout file:\$PASS
tr -d "\n" < \$PASS > \$SSL/ssl-keystore-password.txt
tr -d "\n" < \$PASS > \$SSL/ssl-certificate-password.txt
chmod 600 \$SSL/ssl-keystore.tmp \$SSL/ssl-keystore-password.txt \$SSL/ssl-certificate-password.txt
mv \$SSL/ssl-keystore.tmp \$SSL/ssl-keystore.txt
if [ -f \$SSL/certificate.p12 ]; then cp \$SSL/ssl-keystore.txt \$SSL/certificate.p12; fi
if command -v nginx >/dev/null && pgrep -x nginx >/dev/null; then systemctl reload nginx || true; fi
HK
chmod 755 "$HOOK"
"$HOOK"
echo "keystore written; the socket server reloads it by itself when ssl-keystore.txt changes"

if [ $ENABLE_SSL_PORTS = 1 ]; then
    [ -f "$PROTOCOL_XML" ] || { echo "missing $PROTOCOL_XML (is the Mail Server socket plugin installed?)" >&2; exit 1; }
    cp -a "$PROTOCOL_XML" "$PROTOCOL_XML.$STAMP"
    python3 - "$PROTOCOL_XML" <<'PY'
import re
import sys
path = sys.argv[1]
text = open(path).read()
for name in ("smtps", "imaps"):
    pattern = re.compile(r"(<name>%s</name>\s*<active>)false(</active>)" % name)
    text, count = pattern.subn(r"\1true\2", text)
    print("%s: %s" % (name, "enabled" if count else "already active or not found"))
open(path, "w").write(text)
PY
fi

if [ $RESTART = 1 ]; then
    (cd "$HOME_DIR" && bash cli.sh "restart socket")
    sleep 15
fi

ss -ltn | grep -E ':(25|587|465|143|993)\b' || echo "no mail port is listening yet"
openssl x509 -in "/etc/letsencrypt/live/$LINEAGE/cert.pem" -noout -enddate -ext subjectAltName
