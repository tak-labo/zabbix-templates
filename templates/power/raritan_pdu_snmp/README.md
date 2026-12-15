# Raritan PDU by SNMP

Monitors a Raritan PX3 intelligent PDU over SNMPv2c using the vendor's PDU2-MIB (enterprise 1.3.6.1.4.1.13742.6).
It reads the inlet (PDU 1, inlet 1) and discovers every outlet.

Zabbix version: 8.0 (export format 8.0).

## Tested with

- Raritan PX3-5138JR (inlet and outlet metering, outlet switching), firmware 4.3.13.5, Zabbix 8.0.

Other PX3 models should work. The template reads inlet 1 of PDU 1 only. Outlet current/power/energy items need outlet
metering: on a model without it they turn unsupported (disable them on the host).

## Setup

1. Enable SNMP v2c (read-only) on the PDU (Device Settings > Network Services > SNMP) and set a community.
2. Import `template_raritan_pdu_snmp.yaml` (Data collection > Templates > Import).
3. Create a host with an SNMP interface (version 2, bulk on) and link `Raritan PDU by SNMP`.
4. Set the host macro `{$SNMP_COMMUNITY}` to the community (store it as a secret macro).

The template does not include ICMP checks; link `ICMP Ping` as well if you want packet-loss triggers.

## Macros

| Macro | Default | Description |
|---|---|---|
| `{$SNMP_COMMUNITY}` | (none) | SNMP community, set on the host (not part of the template) |
| `{$POWER.NODATA}` | `5m` | No SNMP answer for this long: the device is considered unreachable |
| `{$PDU.CURRENT.MAX.WARN}` | `12` | Inlet current (A) above which a warning is raised |

## Items

| Name | Key | Unit |
|---|---|---|
| Uptime (SNMP) | `system.uptime[sysUpTime.0]` | uptime |
| Model | `raritan.model` |  |
| Inlet: current | `raritan.inlet.current` | A |
| Inlet: voltage | `raritan.inlet.voltage` | V |
| Inlet: active power | `raritan.inlet.power` | W |
| Inlet: apparent power | `raritan.inlet.apparent_power` | VA |
| Inlet: power factor | `raritan.inlet.power_factor` |  |
| Inlet: frequency | `raritan.inlet.frequency` | Hz |
| Inlet: active energy | `raritan.inlet.energy` | Wh |

## Discovery rules

**Outlet discovery** (`raritan.outlet.discovery`, every 1h): one set of prototypes per outlet. The name of an outlet may be empty.

| Prototype | Key | Unit |
|---|---|---|
| Outlet {#OLABEL} {#ONAME}: switched on | `raritan.outlet.state[{#SNMPINDEX}]` |  |
| Outlet {#OLABEL} {#ONAME}: current | `raritan.outlet.current[{#SNMPINDEX}]` | A |
| Outlet {#OLABEL} {#ONAME}: active power | `raritan.outlet.power[{#SNMPINDEX}]` | W |
| Outlet {#OLABEL} {#ONAME}: active energy | `raritan.outlet.energy[{#SNMPINDEX}]` | Wh |

## Triggers

| Name | Expression | Severity |
|---|---|---|
| Raritan PDU: No SNMP data for {$POWER.NODATA} | `nodata(/Raritan PDU by SNMP/system.uptime[sysUpTime.0],{$POWER.NODATA})=1` | High |
| Raritan PDU: Inlet current is high (over {$PDU.CURRENT.MAX.WARN}A) | `min(/Raritan PDU by SNMP/raritan.inlet.current,5m)>{$PDU.CURRENT.MAX.WARN}` | Warning |

## Value maps

`Raritan outlet state`

## License

MIT, see the repository `LICENSE`.
