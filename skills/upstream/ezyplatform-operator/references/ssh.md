# SSH to an EzyPlatform server (last resort)

Only when the API cannot do it and the user agreed in this session. Use the user's own SSH config/agent (`ssh <host alias>`); never ask for, store or print private keys or passwords.

## Layout of an installation (`$EZYPLATFORM_HOME`, the folder the EzyPlatform zip was unpacked to)

| Path | What |
|---|---|
| `admin/`, `web/`, `socket/` | each target: `lib/`, `plugins/<module>/` (`lib/*.jar`, `resources/`, `menus.properties`, `module.properties`), `web/themes/<module>/`, `resources/messages/`, `start-service.sh`, `stop-service.sh`, `restart-service.sh` |
| `logs/` | logs of each target: the first place to look for 500 errors and failed jobs |
| `settings/` | `setup.properties` (database URL/user/**password**), keys: secrets, never print or copy them |
| `.runtime/<target>/plugins.txt`, `themes.txt` | which modules are active |
| `upload/`, `backup/`, `data/` | uploaded bundles, platform backups, media/data files |
| `cli.sh` | EzyPlatform CLI (version, install helpers) |

## Rules

- Read-only first: `tail -n 200 logs/...`, `grep`, `ls -la`, `df -h`, `free -m`, `ps aux | grep java`, `systemctl status ...`. Summarise logs; quote only the relevant lines, with secrets and personal data masked.
- Before each changing command (restart, edit, delete, chmod, database statement) show it and wait for approval; back up the file first (`cp f f.bak-$(date +%Y%m%d%H%M%S)`).
- Module folders are immutable at runtime: never edit plugin jars or resources by hand; install/upgrade through admin Modules. A changed module file looks like tampering.
- Prefer the target scripts (`admin/restart-service.sh`) or the admin API (`POST /api/v1/restart`) over killing processes. Restarting `admin` ends the API session for a while; restarting `web` drops site visitors.
- Database: read-only queries only unless the user asks for a precise fix; run any write inside a transaction, show the affected row count before committing, and dump the rows first.
- Leave nothing behind: no temporary files, no extra keys, no open tunnels.
