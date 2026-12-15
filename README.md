# zabbix-templates

Original Zabbix templates, in the export format of Zabbix 8.0 (import with Data collection > Templates > Import).
Layout follows the official repository: `templates/<category>/<name>/template_<name>.yaml` plus a `README.md` with
purpose, tested devices, macros, items and triggers.

## Templates

| Template | Category | Description |
|---|---|---|
| [Raritan PDU by SNMP](templates/power/raritan_pdu_snmp/README.md) | power | Raritan PX3 PDU (PDU2-MIB): inlet power, current, voltage, energy, outlet discovery |
| [UPS RFC1628 by SNMP](templates/power/ups_rfc1628_snmp/README.md) | power | UPS with a standard UPS-MIB (RFC 1628) SNMP card: battery, input/output, load |

## License

MIT, see [LICENSE](LICENSE).
