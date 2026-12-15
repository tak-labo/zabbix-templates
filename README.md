# zabbix-templates

[![CI](https://github.com/tak-labo/zabbix-templates/actions/workflows/ci.yml/badge.svg)](https://github.com/tak-labo/zabbix-templates/actions/workflows/ci.yml)

Original Zabbix templates, in the export format of Zabbix 8.0 (import with Data collection > Templates > Import).
Layout follows the official repository: `templates/<category>/<name>/template_<name>.yaml` plus a `README.md` with
purpose, tested devices, macros, items and triggers.

## Templates

| Template | Category | Description |
|---|---|---|
| [Raritan PDU by SNMP](templates/power/raritan_pdu_snmp/README.md) | power | Raritan PX3 PDU (PDU2-MIB): inlet power, current, voltage, energy, outlet discovery |
| [UPS RFC1628 by SNMP](templates/power/ups_rfc1628_snmp/README.md) | power | UPS with a standard UPS-MIB (RFC 1628) SNMP card: battery, input/output, load |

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
