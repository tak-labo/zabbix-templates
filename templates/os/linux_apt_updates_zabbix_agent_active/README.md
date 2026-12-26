# Linux APT updates by Zabbix agent active

Pending OS package updates on Debian, Ubuntu and Proxmox VE hosts: upgradable and security updates, held packages, reboot required,
age of the package lists and the package names. A root systemd timer writes the state to a JSON file once an hour; Zabbix agent 2
only reads that file (active checks). The collector only simulates (`apt-get -s dist-upgrade`, `apt-mark showhold`): it never runs
`apt update`, installs or upgrades anything.

Zabbix version: 8.0 (export format 8.0).

## Tested with

- Ubuntu 26.04 and 24.04, Debian 13 (VMs and LXC containers), Proxmox VE 9 and Proxmox Backup Server, Zabbix 8.0 with agent 2.

## Setup

On every host (as root):

1. `install -d /var/lib/apt-status`
2. `install -m 0755 apt_status.py /usr/local/sbin/apt-status`
3. Copy `apt-status.service` and `apt-status.timer` to `/etc/systemd/system/` and `99apt-status` to `/etc/apt/apt.conf.d/`
   (it records the time of the last successful `apt update`).
4. `systemctl daemon-reload && systemctl enable --now apt-status.timer && systemctl start apt-status.service`
5. Something has to refresh the package lists (`APT::Periodic::Update-Package-Lists "1";`, or the daily update timer of
   Proxmox); a minimal Debian container has neither.

In Zabbix: import `template_linux_apt_updates_zabbix_agent_active.yaml` and link **Linux APT updates by Zabbix agent active** to the host. If the agent restricts keys, allow
`vfs.file.contents[/var/lib/apt-status/status.json]`.

For an overview of all hosts, add a *Top hosts* widget to a global dashboard, sorted (descending) by the item
`APT: urgency score`, with columns for the other `APT:` items.

## Macros

| Macro | Default | Description |
|---|---|---|
| `{$APT.SECURITY.MAX.AGE}` | `7d` | Security updates may stay pending this long |
| `{$APT.REBOOT.MAX.AGE}` | `7d` | A reboot may stay pending this long |
| `{$APT.LISTS.MAX.AGE}` | `3d` | Longest time without a successful apt update |

## Items

| Name | Key |
|---|---|
| APT: state file | `vfs.file.contents[/var/lib/apt-status/status.json]` |
| APT: upgradable packages | `apt.pending` |
| APT: security updates | `apt.security` |
| APT: held packages | `apt.held` |
| APT: reboot required | `apt.reboot_required` |
| APT: security updates pending since | `apt.security_since` |
| APT: reboot required since | `apt.reboot_since` |
| APT: package lists last updated | `apt.lists_updated` |
| APT: state collected | `apt.collected` |
| APT: urgency score | `apt.urgency` |
| APT: upgradable package names | `apt.packages` |
| APT: security update package names | `apt.security_packages` |

## Triggers

| Name | Expression | Severity |
|---|---|---|
| APT: security updates pending for more than {$APT.SECURITY.MAX.AGE} ({ITEM.LASTVALUE1} packages) | `last(/Linux APT updates by Zabbix agent active/apt.security)>0 and now()-last(/Linux APT updates by Zabbix agent active/apt.security_since)>{$APT.SECURITY.MAX.AGE}` | Warning |
| APT: reboot required for more than {$APT.REBOOT.MAX.AGE} | `last(/Linux APT updates by Zabbix agent active/apt.reboot_required)=1 and now()-last(/Linux APT updates by Zabbix agent active/apt.reboot_since)>{$APT.REBOOT.MAX.AGE}` | Information |
| APT: package lists not updated for {$APT.LISTS.MAX.AGE} | `now()-last(/Linux APT updates by Zabbix agent active/apt.lists_updated)>{$APT.LISTS.MAX.AGE}` | Warning |
| APT: update state not collected for a day | `now()-last(/Linux APT updates by Zabbix agent active/apt.collected)>1d or nodata(/Linux APT updates by Zabbix agent active/apt.collected,1d)=1` | Warning |

## Dashboard

The template carries the dashboard **OS package updates** (Monitoring > Hosts > Dashboards, per host).

## Notes

- Held packages and phased updates (Ubuntu) are not counted as upgradable.
- Reboot required: `/var/run/reboot-required`, or a newer kernel of the running flavour in `/boot` (Proxmox VE writes no flag file).
  A pinned older kernel stays "required".

## License

MIT, see the repository `LICENSE`.
