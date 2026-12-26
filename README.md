# zabbix-templates

[![CI](https://github.com/tak-labo/zabbix-templates/actions/workflows/ci.yml/badge.svg)](https://github.com/tak-labo/zabbix-templates/actions/workflows/ci.yml)

Original Zabbix templates, in the export format of Zabbix 8.0 (import with Data collection > Templates > Import).
Layout follows the official repository: `templates/<category>/<name>/template_<name>.yaml` plus a `README.md` with
purpose, tested devices, macros, items and triggers.

## Templates

| Template | Category | Description |
|---|---|---|
| [Raritan PX3-5138JR by HTTP](templates/power/raritan_px3_5138jr_http/README.md) | power | Raritan PX3-5138JR PDU over HTTPS (built-in Prometheus endpoint): inlet and outlet power, current, voltage, energy; Japan defaults |
| [UPS RFC1628 by SNMP](templates/power/ups_rfc1628_snmp/README.md) | power | UPS with a standard UPS-MIB (RFC 1628) SNMP card: battery, input/output, load; Japan defaults |
| [APC Smart-UPS by SNMP JP 100V](templates/power/apc_smartups_snmp_jp100v/README.md) | power | APC Smart-UPS 1200 (Japan 100 V) over SNMP, PowerNet-MIB: battery, input/output, load, self-test; Japan defaults |
| [Linux APT updates by Zabbix agent](templates/os/linux_apt_updates_zabbix_agent/README.md) | os | Pending / security / held APT updates, reboot required and package list age on Debian, Ubuntu and Proxmox (passive agent) |
| [Linux APT updates by Zabbix agent active](templates/os/linux_apt_updates_zabbix_agent_active/README.md) | os | The same with active checks |

## Contributing / CI

Open a pull request; these checks must pass (`.github/workflows/ci.yml`):

- `lint`: yamllint (`.yamllint.yaml`) on the template YAML.
- `validate`: `scripts/validate_templates.py` checks `zabbix_export.version: '8.0'`, unique UUIDv4s and template names,
  one `README.md` and exactly one `template_*.yaml` per template directory, at least one dashboard per template,
  every `{$MACRO}` used is defined by the template, and no private data (private IPs, e-mail addresses,
  homelab hostnames, non-placeholder community/password macro values). Its own tests run first.
- `import`: starts a throwaway Zabbix 8.0 (docker compose, images pinned by digest) and imports every template
  through `configuration.import`.

Run the first two locally: `pip install -r requirements-ci.txt`, then
`yamllint -c .yamllint.yaml templates`, `python -m unittest discover -s tests` and `python scripts/validate_templates.py .`.
Actions are limited to GitHub-owned ones, pinned to a full commit SHA.

## License

MIT, see [LICENSE](LICENSE).
