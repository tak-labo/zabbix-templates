# UPS RFC1628 by SNMP

Monitors any UPS whose network card implements the standard UPS-MIB (RFC 1628, 1.3.6.1.2.1.33): battery status, charge and runtime, input and output electrical values, output source and load. Input and output readings are those of the first line (phase 1). Thresholds default to Japanese 100 V mains.

Zabbix version: 8.0 (export format 8.0).

## Tested with

- OMRON BN75R with a LANBit SNMP card (firmware string `SC21 v1.52`), Zabbix 8.0.

Use an APC-specific template for APC cards; this one is for cards that only speak the standard MIB.

## Setup

1. Enable SNMP v2c (read-only) on the UPS network card and set a community.
2. Import `template_ups_rfc1628_snmp.yaml` (Data collection > Templates > Import).
3. Create a host with an SNMP interface (version 2, bulk on) and link `UPS RFC1628 by SNMP`.
4. Set the host macro `{$SNMP_COMMUNITY}` to the community (store it as a secret macro).

## Macros

| Macro | Default | Description |
|---|---|---|
| `{$POWER.NODATA}` | `5m` | No SNMP answer for this long: the device is considered unreachable |
| `{$POWER.VOLT.NOMINAL}` | `100` | Nominal mains voltage (V); informational, the limits below are what triggers use |
| `{$POWER.VOLT.LOW.WARN}` | `90` | Voltage (V) below which a problem is raised (Japan 100 V: -10 %) |
| `{$POWER.VOLT.HIGH.WARN}` | `110` | Voltage (V) above which a problem is raised (Japan 100 V: +10 %) |
| `{$POWER.VOLT.HYST}` | `3` | Hysteresis (V): a voltage problem recovers only this far inside the limit |
| `{$POWER.FREQ.1}` | `50` | First valid mains frequency (Hz): 50 Hz, eastern Japan |
| `{$POWER.FREQ.2}` | `60` | Second valid mains frequency (Hz): 60 Hz, western Japan |
| `{$POWER.FREQ.TOL}` | `1` | Tolerance (Hz) around either valid frequency |
| `{$UPS.LOAD.MAX.WARN}` | `80` | Output load (%) above which a warning is raised |
| `{$UPS.CHARGE.MIN.WARN}` | `50` | Battery charge (%) below which a warning is raised |
| `{$UPS.RUNTIME.MIN.WARN}` | `5` | Estimated runtime (minutes) below which a warning is raised |

The defaults are for **Japan: 100 V mains at 50 Hz (east) or 60 Hz (west)**. A voltage problem is raised below `{$POWER.VOLT.LOW.WARN}` or above `{$POWER.VOLT.HIGH.WARN}` and recovers only `{$POWER.VOLT.HYST}` volts inside the limit (hysteresis). A frequency problem is raised when the frequency is outside both `{$POWER.FREQ.1}` and `{$POWER.FREQ.2}` by more than `{$POWER.FREQ.TOL}` Hz. For other mains (for example 200 V or 230 V/50 Hz) change these macros on the template or per host, e.g. `{$POWER.VOLT.LOW.WARN}`=207 and `{$POWER.VOLT.HIGH.WARN}`=253 for 230 V; `{$POWER.VOLT.NOMINAL}` is informational. Every threshold is a macro, so no trigger has to be edited.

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
| UPS: Input frequency is out of range ({$POWER.FREQ.1} or {$POWER.FREQ.2} Hz, tolerance {$POWER.FREQ.TOL}) | `(avg(/UPS RFC1628 by SNMP/ups.input.frequency,3m)<{$POWER.FREQ.1}-{$POWER.FREQ.TOL} or avg(/UPS RFC1628 by SNMP/ups.input.frequency,3m)>{$POWER.FREQ.1}+{$POWER.FREQ.TOL}) and (avg(/UPS RFC1628 by SNMP/ups.input.frequency,3m)<{$POWER.FREQ.2}-{$POWER.FREQ.TOL} or avg(/UPS RFC1628 by SNMP/ups.input.frequency,3m)>{$POWER.FREQ.2}+{$POWER.FREQ.TOL})` | Warning |
| UPS: Input voltage is low (under {$POWER.VOLT.LOW.WARN}V) | `max(/UPS RFC1628 by SNMP/ups.input.voltage,3m)<{$POWER.VOLT.LOW.WARN}`<br>recovery: `min(/UPS RFC1628 by SNMP/ups.input.voltage,3m)>={$POWER.VOLT.LOW.WARN}+{$POWER.VOLT.HYST}` | Warning |
| UPS: Input voltage is high (over {$POWER.VOLT.HIGH.WARN}V) | `min(/UPS RFC1628 by SNMP/ups.input.voltage,3m)>{$POWER.VOLT.HIGH.WARN}`<br>recovery: `max(/UPS RFC1628 by SNMP/ups.input.voltage,3m)<={$POWER.VOLT.HIGH.WARN}-{$POWER.VOLT.HYST}` | Warning |
| UPS: Running on battery | `last(/UPS RFC1628 by SNMP/ups.output.source)=5` | High |
| UPS: Output frequency is out of range ({$POWER.FREQ.1} or {$POWER.FREQ.2} Hz, tolerance {$POWER.FREQ.TOL}) | `(avg(/UPS RFC1628 by SNMP/ups.output.frequency,3m)<{$POWER.FREQ.1}-{$POWER.FREQ.TOL} or avg(/UPS RFC1628 by SNMP/ups.output.frequency,3m)>{$POWER.FREQ.1}+{$POWER.FREQ.TOL}) and (avg(/UPS RFC1628 by SNMP/ups.output.frequency,3m)<{$POWER.FREQ.2}-{$POWER.FREQ.TOL} or avg(/UPS RFC1628 by SNMP/ups.output.frequency,3m)>{$POWER.FREQ.2}+{$POWER.FREQ.TOL})` | Warning |
| UPS: Output voltage is low (under {$POWER.VOLT.LOW.WARN}V) | `max(/UPS RFC1628 by SNMP/ups.output.voltage,3m)<{$POWER.VOLT.LOW.WARN}`<br>recovery: `min(/UPS RFC1628 by SNMP/ups.output.voltage,3m)>={$POWER.VOLT.LOW.WARN}+{$POWER.VOLT.HYST}` | Warning |
| UPS: Output voltage is high (over {$POWER.VOLT.HIGH.WARN}V) | `min(/UPS RFC1628 by SNMP/ups.output.voltage,3m)>{$POWER.VOLT.HIGH.WARN}`<br>recovery: `max(/UPS RFC1628 by SNMP/ups.output.voltage,3m)<={$POWER.VOLT.HIGH.WARN}-{$POWER.VOLT.HYST}` | Warning |
| UPS: Output load is high (over {$UPS.LOAD.MAX.WARN}% for 5m) | `min(/UPS RFC1628 by SNMP/ups.output.load,5m)>{$UPS.LOAD.MAX.WARN}` | Average |

## Dashboard

The template carries the dashboard **UPS** (Monitoring > Hosts > Dashboards, per host):

- Page **Battery and load**: Battery status, Output source, Seconds on battery, Estimated runtime, Battery charge, Output load, Input voltage (100 V), Battery charge and runtime, Output load, Input and output voltage, Input and output frequency, Battery voltage, Seconds on battery, Current problems

## Value maps

`UPS battery status`, `UPS output source`

## License

MIT, see the repository `LICENSE`.
