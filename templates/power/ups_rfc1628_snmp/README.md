# UPS RFC1628 by SNMP

Monitors any UPS whose network card implements the standard UPS-MIB (RFC 1628, 1.3.6.1.2.1.33):
battery status, charge and runtime, input and output electrical values, output source and load.
Input and output readings are those of the first line (phase 1).

Zabbix version: 8.0 (export format 8.0).

## Tested with

- OMRON BN75R with a LANBit SNMP card (firmware string `SC21 v1.52`), Zabbix 8.0.

Use the shipped `APC UPS by SNMP` template for APC cards; this one is for cards that only speak the standard MIB.

## Setup

1. Enable SNMP v2c (read-only) on the UPS network card and set a community.
2. Import `template_ups_rfc1628_snmp.yaml` (Data collection > Templates > Import).
3. Create a host with an SNMP interface (version 2, bulk on) and link `UPS RFC1628 by SNMP`.
4. Set the host macro `{$SNMP_COMMUNITY}` to the community (store it as a secret macro).

## Macros

| Macro | Default | Description |
|---|---|---|
| `{$SNMP_COMMUNITY}` | (none) | SNMP community, set on the host (not part of the template) |
| `{$POWER.NODATA}` | `5m` | No SNMP answer for this long: the device is considered unreachable |
| `{$UPS.LOAD.MAX.WARN}` | `80` | Output load (%) above which a warning is raised |
| `{$UPS.CHARGE.MIN.WARN}` | `50` | Battery charge (%) below which a warning is raised |
| `{$UPS.RUNTIME.MIN.WARN}` | `5` | Estimated runtime (minutes) below which a warning is raised |

## Items

| Name | Key | Unit |
|---|---|---|
| Uptime (SNMP) | `system.uptime[sysUpTime.0]` | uptime |
| Manufacturer | `ups.manufacturer` |  |
| Model | `ups.model` |  |
| Battery status | `ups.battery.status` |  |
| Seconds on battery | `ups.battery.seconds_on_battery` | s |
| Estimated runtime | `ups.battery.runtime` | s |
| Battery charge | `ups.battery.charge` | % |
| Battery voltage | `ups.battery.voltage` | V |
| Input frequency | `ups.input.frequency` | Hz |
| Input voltage | `ups.input.voltage` | V |
| Output source | `ups.output.source` |  |
| Output frequency | `ups.output.frequency` | Hz |
| Output voltage | `ups.output.voltage` | V |
| Output load | `ups.output.load` | % |

## Triggers

| Name | Expression | Severity |
|---|---|---|
| UPS: No SNMP data for {$POWER.NODATA} | `nodata(/UPS RFC1628 by SNMP/system.uptime[sysUpTime.0],{$POWER.NODATA})=1` | High |
| UPS: Battery is low | `last(/UPS RFC1628 by SNMP/ups.battery.status)=3` | High |
| UPS: Battery is depleted | `last(/UPS RFC1628 by SNMP/ups.battery.status)=4` | Disaster |
| UPS: Estimated runtime is short (under {$UPS.RUNTIME.MIN.WARN}m) | `max(/UPS RFC1628 by SNMP/ups.battery.runtime,5m)<{$UPS.RUNTIME.MIN.WARN}*60` | Average |
| UPS: Battery charge is low (under {$UPS.CHARGE.MIN.WARN}%) | `max(/UPS RFC1628 by SNMP/ups.battery.charge,5m)<{$UPS.CHARGE.MIN.WARN}` | Average |
| UPS: Running on battery | `last(/UPS RFC1628 by SNMP/ups.output.source)=5` | High |
| UPS: Output load is high (over {$UPS.LOAD.MAX.WARN}% for 5m) | `min(/UPS RFC1628 by SNMP/ups.output.load,5m)>{$UPS.LOAD.MAX.WARN}` | Average |

## Value maps

`UPS battery status`, `UPS output source`

## License

MIT, see the repository `LICENSE`.
