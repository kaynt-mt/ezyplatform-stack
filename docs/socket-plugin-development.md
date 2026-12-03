# Socket-plugin development guide

> **Track A — how-to / using / operating** *(mixed — primary A)*. Primarily a build/package/deploy how-to. Its socket-lane runtime model, packaging contract, and wiring are a verified Track B mechanism layer — see the Track B docs in the [docs index](README.md#the-two-research-tracks).

How to build, package, deploy, and verify a **socket plugin** — the third runtime lane of EzyPlatform
(alongside the admin and web HTTP lanes). Realtime features (chat, games, IoT, live updates, and even
full protocol servers like SMTP/IMAP) live here.

**Verification status of this guide:** the socket-plugin *anatomy, packaging contract, configuration
schema, and runtime wiring* below are **VERIFIED-DEV 2026-12-01** — reverse-engineered from the live
`mail-server` socket plugin running on the sandbox socket lane (core 1.6.1) and cross-checked against
`ezychat`/`ezygame`/`socket-monitor`. Where behavior is unverified the guide says so explicitly and links
the open question. The mail-server plugin is the canonical reference throughout — it is the only public
example of a **pluggable-protocol** socket plugin and the most architecturally complete socket plugin in
the ecosystem.

> **Read this together with** [skills/ezy-build-plugin/SKILL.md](../skills/ezy-build-plugin/SKILL.md) —
> the scaffolding/build/package mechanics are shared across all plugin lanes. This guide covers only what
> is *different* about the socket lane.

---

## 1. When you need a socket plugin (and when you don't)

Build a socket plugin when the feature needs **persistent, stateful, bidirectional, or non-HTTP
connections**:

- realtime push to connected clients (chat, notifications, live dashboards, game state)
- a custom TCP/UDP protocol server (mail-server runs SMTP + IMAP; ezyiot intends MQTT)
- long-lived connection identity (presence, sessions, rooms/lobbies)
- reacting to platform login/logout events in realtime

Do **not** build one for request/response CRUD, admin screens, or content pages — those belong to the
admin/web HTTP lanes. The upstream skills actively tell users to "leave socket out unless needed"; that
advice is correct for CRUD plugins but leaves realtime builders with no guidance, which is the gap this
guide fills.

---

## 2. The socket lane runtime model — verified

The socket lane is an **EzyFox server** (`com.tvd12.ezyfoxserver`) — a separate JVM process from the
admin/web lanes, with its own classpath, logs, and lifecycle.

**Critical operational facts (verified 2026-12-01):**

- The container entrypoint **does not start the socket lane** — only admin and web. Start it manually:
  `docker compose exec ezyplatform bash -lc 'cd /app/ezyplatform && bash cli.sh "start socket"'`.
- You **must** start it with `/app/ezyplatform` as the working directory. The generated `start-service.sh`
  uses a **relative** classpath (`lib/*:…:socket/lib/*:socket/settings`) that only resolves the
  ezyfox-server jars from `/app/ezyplatform`. Starting from inside `socket/` dies silently with
  `NoClassDefFoundError: com/tvd12/ezyfoxserver/EzyRunner` (and because output is redirected to
  `/dev/null` you see nothing). See [troubleshooting.md](troubleshooting.md) — socket lane section.
- Console log is `/app/ezyplatform/logs/socket-console.log` (relative to `/app/ezyplatform`, so `logs/`
  must exist there) — **not** `socket/logs/`.
- A stale PID file `socket/.runtime/ezyfox_server_instance.pid` blocks restarts silently — remove it
  before restarting. If you started the lane twice you can get two JVMs holding the same ports
  (`BindException`); `pkill -f SocketStartup`, remove the PID file, start once.
- On a clean boot you will see `EzyZonesStarter start zones: [<zone names>]` then the EZFREADY banner and
  `socket server start successfully!!!`.

**The modules-classpath requirement — the most important startup fact (verified 2026-12-01):** the socket
launcher builds `CLASSPATH=lib/*:external/lib/*:external/resources:settings:socket/lib/*:socket/settings:$1`
where `$1` is the **modules classpath**. If `$1` does not include every `socket/plugins/<name>/lib/*`, each
affected plugin's entry loader throws `ClassNotFoundException`
(`SocketSettingsDecorator can not get entry loader of packageName: … due to: class java.lang.ClassNotFoundException`)
and the plugin **silently never loads — even though its `<protocol>` entries still register in the settings
dump**, a misleading half-state where the zone appears but nothing works. The platform `cli`/`ctl` assembles
this classpath for you; if you start `SocketStartup` by hand you must build it yourself, e.g. every
`socket/plugins/*/lib/*` joined with the platform separator (`;` on Windows, `:` on Linux/macOS). Verify a
correct start with `grep "added plugin" logs/socket-console.log` and the `start zones: […]` line — your
plugin should appear in both. On Windows native, launch the JVM with Windows-style paths (gitbash `/c/…`
paths fail silently) and `/c/ezyplatform-dev-site/ezyplatform`-equivalent as the working directory.

### Zones, plugins, and apps

The socket server is organized into **zones**. A zone is a namespace with its own user-management,
session limits, and streaming config. Plugins and apps attach to zones:

- Boot log on the sandbox: `start zones: [game, chat, mail-server, admin, user]`.
- A plugin registers into a zone via its `zone.name` (see §3). Several zones exist by default
  (`admin`, `user`, `game`, `chat`); a plugin can also define its **own** zone (mail-server uses
  `zone.name=mail-server`).
- **socket-plugin vs socket-app:** a *plugin* extends the platform (services, protocol servers, event
  handling); an *app* is a client-facing realtime application end users connect to (e.g. lucky-wheel's
  spin game, ezychat's chat app). `module.properties` `type` distinguishes them. Most realtime features a
  user builds are socket-**apps** that may or may not need an accompanying plugin.

---

## 3. The socket-plugin packaging contract — verified

A socket plugin ships inside the same `<name>-<version>.zip` as the rest of the plugin, in the
`socket-plugin` module. Once installed it lands at `socket/plugins/<name>/` with this layout:

```
socket/plugins/<name>/
├── lib/                                  # the socket-plugin jar + its dependencies
│   ├── <name>-socket-plugin-<ver>.jar
│   └── <name>-sdk-<ver>.jar              # shared code, byte-identical across lanes
├── module.properties                     # the wiring contract (below)
├── <name>-zone-settings.xml              # zone configuration (if the plugin owns a zone)
└── <name>-protocol-settings.xml          # protocol server declarations (optional)
```

### `module.properties` — the wiring contract (verified from mail-server)

```properties
type=socket-plugin
version=0.0.1
package=org.youngmonkeys.mail.server
project_name=Mail Server
zone.name=mail-server
entry_loader=org.youngmonkeys.mail.server.socket.plugin.PluginEntryLoader
listen_events=USER_LOGIN
zone.setting_file=mail-server-zone-settings.xml
protocol.setting_file=mail-server-protocol-settings.xml
description=Socket plugin for Mail Server
author=you
```

| Key | Meaning |
|---|---|
| `type` | `socket-plugin` (or `socket-app`). |
| `package` | the plugin's root Java package — the bean-scan root for this plugin's socket lane. |
| `zone.name` | the zone this plugin attaches to / defines. |
| `entry_loader` | fully-qualified class implementing the plugin entry point (see §4). **Required.** |
| `listen_events` | comma-separated platform events the plugin subscribes to (e.g. `USER_LOGIN`). |
| `zone.setting_file` | the zone config XML filename (only if the plugin owns/configures a zone). |
| `protocol.setting_file` | the protocol-server declarations XML (only if the plugin opens ports). |

### `<name>-zone-settings.xml` — zone configuration schema (verified)

```xml
<settings …>
    <max-users>10000</max-users>
    <streaming>
        <enable>true</enable>
    </streaming>
    <user-management>
        <allow-guest-login>false</allow-guest-login>
        <guest-name-prefix>Guest#</guest-name-prefix>
        <user-max-idle-time>15</user-max-idle-time>
        <max-session-per-user>15</max-session-per-user>
        <user-name-pattern>^[a-zA-Z0-9_.#]{3,36}$</user-name-pattern>
    </user-management>
</settings>
```

Key knobs: `max-users` (zone capacity), `streaming` (enable binary streaming), `allow-guest-login`
(whether unauthenticated guests may join — relevant for games/wheels), `user-max-idle-time` (minutes),
`max-session-per-user` (concurrent connections per account), `user-name-pattern` (username validation).

### `<name>-protocol-settings.xml` — opening ports (verified from mail-server + ezyiot)

This is how a socket plugin becomes a **protocol server**. Each `<protocol>` declares a listener:

```xml
<protocols …>
    <protocol>
        <name>mqtt</name>
        <active>true</active>
        <port>1883</port>
        <ssl-active>false</ssl-active>
        <server-creator>org.youngmonkeys.ezyiot.socket.plugin.mqtt.MqttServerCreator</server-creator>
    </protocol>
    <!-- variants for TLS/websocket: mqtts/8883, mqtt-ws/8083, mqtt-wss/8084 -->
</protocols>
```

- `<server-creator>` is a class implementing the pluggable-protocol SPI (`EzyProtocolServerCreator` —
  mail-server is the **only public example** of this SPI in the ecosystem).
- `<active>` toggles the listener without removing the config.
- mail-server declares `smtp`/`smtps`/`imap`/`imaps` this way and they bind on boot (`smtp server started
  at: 0.0.0.0:25 … starttls: true`).

> **✅ Verified 2026-12-01:** a protocol server binds when (a) `<active>true</active>`, (b) the
> `<server-creator>` class is loadable, and (c) **the plugin jar is on the modules classpath** (see §2). The
> earlier mystery — ezyiot's MQTT never binding despite `<active>true</active>` — is settled: it was an
> environment/startup artifact, not a platform defect. On a clean runtime with correct startup, ezyiot's
> `MqttServerCreator` binds `mqtt server started at: 0.0.0.0:1883` and the server is standard MQTT 3.1.1
> with mandatory authentication (anonymous/bad-credential CONNECTs get return code 4). If your protocol
> server doesn't bind, first check `logs/socket-console.log` for a `ClassNotFoundException` on your entry
> loader — that is the classpath problem, not a protocol problem.

---

## 4. The entry loader and plugin entry — verified

The `entry_loader` class is the plugin's socket-lane entry point. Verified shape from mail-server:

```java
// org.youngmonkeys.mail.server.socket.plugin.PluginEntryLoader
public class PluginEntryLoader extends EzyAbstractPluginEntryLoader {
    @Override
    public EzyPluginEntry load() {          // returns the plugin entry
        return new PluginEntry();
    }

    // inner class — the actual plugin entry
    public static class PluginEntry extends … { /* wires beans/config */ }
}
```

- Extend `com.tvd12.ezyfoxserver.ext.EzyAbstractPluginEntryLoader`.
- Implement `load()` returning your `EzyPluginEntry` (mail-server uses an inner `PluginEntry` class).
- The plugin entry is where the bean context for the socket lane is assembled — services, repos,
  converters, workers, controllers all register here (mail-server's socket jar is a full layered app:
  `controller/`, `service/`, `repo/`, `converter/`, `worker/`, `config/`, plus the protocol implementations
  `smtp/` and `imap/`).

### Reacting to platform events — `@EzyEventHandler` (verified)

To subscribe to events listed in `listen_events`, write a controller annotated with
`com.tvd12.ezyfox.core.annotation.EzyEventHandler`. mail-server's `UserLoginController`:

```java
@EzyEventHandler
public class UserLoginController extends SocketLoginController {
    // constructor-injected platform socket services:
    public UserLoginController(SocketAdminService adminService, SocketUserService userService) { … }
}
```

- Extend the platform core controller for the event you care about (e.g.
  `org.youngmonkeys.ezyplatform.socket.controller.SocketLoginController` for `USER_LOGIN`).
- Constructor-inject the platform socket services you need (`SocketAdminService`, `SocketUserService`) —
  these are the verified injection points into the platform's socket-lane user/session model.

---

## 5. Layered architecture — the canonical layout (verified from mail-server)

mail-server is the reference for how a serious socket plugin is structured. Mirror this layering:

```
org.example.myplugin.socket.plugin/
├── PluginEntryLoader.java            # entry point (§4)
├── controller/                       # event controllers (@EzyEventHandler), message handlers
├── service/                          # Socket-prefixed business services
├── repo/                             # Socket-prefixed repositories (DB access)
├── converter/                        # entity ⇄ model converters
├── config/                           # configuration beans, worker config
├── worker/                           # background workers (see below)
└── <protocol>/                       # one package per protocol server you implement
```

Notable verified patterns:

- **Services and repos are lane-specific and prefixed** (`SocketMailServerMailboxService`,
  `SocketMailServerMailboxRepository`) — the same logical service exists once per lane with a lane prefix
  (`Admin*`/`Web*`/`Socket*`), all delegating to shared SDK logic. Follow this convention.
- **Background workers** run on the socket lane via `SocketScheduler` — mail-server's
  `SocketMailServerOutboundWorker` (with its `SocketMailServerOutboundWorkerConfig`) retries outbound mail
  on a schedule. The socket lane is the correct home for long-running/scheduled work that must survive
  independent of HTTP requests.
- **Optimistic concurrency / secret hygiene** are handled in the shared SDK and mirrored per-lane.

---

## 6. TLS for socket protocol servers — verified end-to-end

Socket-lane TLS uses the ezyfox SSL keystore mechanism (the same one that secures websocket handshakes):

1. Produce a **JKS/PKCS12 keystore** (despite the `.txt` filename). For dev:
   `keytool -genkeypair -alias certificate -keyalg RSA -keysize 2048 -validity 3650 -keystore ssl-keystore.txt
   -storepass <pw> -keypass <pw> -dname "CN=host" -storetype JKS`. For real certs use the official
   `openssl pkcs12 -export` + `keytool -importkeystore` flow.
2. Place it at `socket/settings/ssl/ssl-keystore.txt`; write the password into
   `socket/settings/ssl/ssl-keystore-password.txt` and `socket/settings/ssl/ssl-certificate-password.txt`
   (plain, no trailing newline).
3. Restart the socket lane. Boot log shows
   `EzySslHandshakeSigner ssl handshake signer: … certificate: CN=…` and each `<ssl-active>`/STARTTLS-capable
   protocol reports `starttls: true` (it is `false` without a keystore).

This is the exact procedure verified end-to-end for mail-server's STARTTLS (authenticated SMTP+IMAP over
TLS). Full details and evidence: [plugins/mail-server.md](plugins/mail-server.md) — TLS section.

> The same keystore gates **implicit-TLS** protocols (`<ssl-active>true</ssl-active>`, e.g. smtps/imaps/
> mqtts) and **WSS** for websocket-facing apps.

---

## 7. Deployment topology — what is verified vs not

- The default compose does **not** publish socket protocol ports. To reach a protocol server from outside
  the container you must add port mappings (e.g. `127.0.0.1:10025:25`).
- Websocket-facing socket apps are reached through the web/reverse-proxy layer; production WSS proxy
  topology is only fragmentarily documented (see [plugins/socket-monitor.md](plugins/socket-monitor.md)
  reverse-proxy notes). **A production-grade WSS/proxy runbook does not exist yet** — this is a known gap.

---

## 8. Verifying your socket plugin on the sandbox

1. Build + package per [skills/ezy-build-plugin/SKILL.md](../skills/ezy-build-plugin/SKILL.md), including
   the socket module in `--modules`.
2. Install + activate (`POST /api/v1/projects/{name}/{version}/install` then
   `POST /api/v1/projects/{name}/activate` with a `{}` body — an empty body NPEs, a small core bug).
3. Start the socket lane correctly (§2) if not already running.
4. Confirm boot: `grep -iE "added plugin|start zones|start successfully" logs/socket-console.log` — your
   plugin should appear as `zone: <zone> added plugin: <name>`.
5. Confirm any protocol servers bound: look for your `<server-creator>`'s start log line and check the
   port listens. **If it does not bind despite `<active>true</active>`, you have hit the same open
   investigation as ezyiot (#51) — capture DEBUG logging before concluding.**
6. Exercise the realtime path with a real client.

---

## 9. Open questions that still block socket development

These are registered in [open-questions.md](open-questions.md) and represent the remaining unknowns a
socket developer will hit:

- ~~**#51 — ezyiot MQTT never binds despite `<active>true</active>`**~~ — **SETTLED 2026-12-01** (see the
  note in §3): MQTT binds fine on a correct start; the wire protocol is standard MQTT 3.1.1 with mandatory
  auth. Only the full topic/payload message shapes (needing a live device session) remain undocumented.
- ~~**#63 — most socket plugins never load on the sandbox**~~ — **SETTLED 2026-12-01** (see §2): the cause
  is the modules classpath / environment, not a platform defect.
- **#49 — game-master-server control-plane semantics** (instance registration, autoscaling).
- **#50 — lucky-wheel socket runtime + theme coexistence** (zone registration, guest login, spin flow).

With the lane bootable and the loading mechanism understood, #49/#50 are now the cheapest remaining socket
verification work — they need only a correct clean-runtime start plus a client.

---

## 10. Reference implementations

| Use as a reference for | Plugin | Why |
|---|---|---|
| Full protocol server (custom TCP protocol, TLS, layered architecture, workers) | [mail-server](plugins/mail-server.md) | Only public `EzyProtocolServerCreator` example; most complete socket plugin; verified end-to-end |
| Client-facing realtime app + plugin combo | ezychat, lucky-wheel | socket-app + socket-plugin packaging; `WebApi*` realtime + socket handlers |
| Minimal socket-plugin / entry-loader skeleton | socket-monitor | smallest socket-plugin; `type=socket-plugin` with just an entry loader |

When in doubt, copy mail-server's structure — it is the architecturally-canonical example and the only one
with end-to-end verified realtime-protocol behavior on the pinned stack version.
