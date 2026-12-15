# APC Smart-UPS by SNMP JP 100V

APC Smart-UPS 1200 (Japanese 100 V model) over SNMP with the PowerNet-MIB, using the high-precision values (0.1 V, 0.1 Hz, 0.1 %). Battery status, charge, runtime, temperature, replace indicator and dates, input and output voltage and frequency, load, output status, last transfer cause and self-test result. Made because the shipped APC template assumes overseas voltages.

Zabbix version: 8.0 (export format 8.0).

## Tested with

- APC Smart-UPS 1200 (SMT1200RMJ1U, Japan 100 V) with the network management card, firmware `UPS 09.8`, Zabbix 8.0.

## Setup

1. Enable SNMP v2c (read-only) on the network management card and set a community.
2. Import `template_apc_smartups_snmp_jp100v.yaml` (Data collection > Templates > Import).
3. Create a host with an SNMP interface (version 2, bulk on) and link `APC Smart-UPS by SNMP JP 100V`.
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
| `{$UPS.TEMP.MAX.WARN}` | `40` | Battery temperature (degrees C) above which a warning is raised |

The defaults are for **Japan: 100 V mains at 50 Hz (east) or 60 Hz (west)**. A voltage problem is raised below `{$POWER.VOLT.LOW.WARN}` or above `{$POWER.VOLT.HIGH.WARN}` and recovers only `{$POWER.VOLT.HYST}` volts inside the limit (hysteresis). A frequency problem is raised when the frequency is outside both `{$POWER.FREQ.1}` and `{$POWER.FREQ.2}` by more than `{$POWER.FREQ.TOL}` Hz. For other mains (for example 200 V or 230 V/50 Hz) change these macros on the template or per host, e.g. `{$POWER.VOLT.LOW.WARN}`=207 and `{$POWER.VOLT.HIGH.WARN}`=253 for 230 V; `{$POWER.VOLT.NOMINAL}` is informational. Every threshold is a macro, so no trigger has to be edited.

## Items

| Name | Key | Unit |
|---|---|---|
| Uptime (SNMP) | `system.uptime[sysUpTime.0]` | uptime |
| Model | `apc.model` |  |
| SKU | `apc.sku` |  |
| Serial number | `apc.serial` |  |
| Firmware | `apc.firmware` |  |
| Date of manufacture | `apc.manufacture_date` |  |
| Battery status | `apc.battery.status` |  |
| Battery replace indicator | `apc.battery.replace` |  |
| Battery last replaced | `apc.battery.last_replace_date` |  |
| Battery recommended replace date | `apc.battery.next_replace_date` |  |
| Battery charge | `apc.battery.charge` | % |
| Estimated runtime | `apc.battery.runtime` | s |
| Battery voltage | `apc.battery.voltage` | V |
| Battery temperature | `apc.battery.temperature` | °C |
| Seconds on battery | `apc.battery.seconds_on_battery` | s |
| Input voltage | `apc.input.voltage` | V |
| Input frequency | `apc.input.frequency` | Hz |
| Last transfer to battery cause | `apc.input.line_fail_cause` |  |
| Output status | `apc.output.status` |  |
| Output voltage | `apc.output.voltage` | V |
| Output frequency | `apc.output.frequency` | Hz |
| Output load | `apc.output.load` | % |
| Output current | `apc.output.current` | A |
| Self-test result | `apc.selftest.result` |  |
| Self-test last run | `apc.selftest.date` |  |

## Triggers

| Name | Expression | Severity |
|---|---|---|
| APC UPS: No SNMP data for {$POWER.NODATA} | `nodata(/APC Smart-UPS by SNMP JP 100V/system.uptime[sysUpTime.0],{$POWER.NODATA})=1` | High |
| APC UPS: Battery is low | `last(/APC Smart-UPS by SNMP JP 100V/apc.battery.status)=3` | High |
| APC UPS: Battery is in a fault condition | `last(/APC Smart-UPS by SNMP JP 100V/apc.battery.status)=4` | Disaster |
| APC UPS: Battery needs replacement | `last(/APC Smart-UPS by SNMP JP 100V/apc.battery.replace)=2` | Warning |
| APC UPS: Battery charge is low (under {$UPS.CHARGE.MIN.WARN}%) | `max(/APC Smart-UPS by SNMP JP 100V/apc.battery.charge,5m)<{$UPS.CHARGE.MIN.WARN}` | Average |
| APC UPS: Estimated runtime is short (under {$UPS.RUNTIME.MIN.WARN}m) | `max(/APC Smart-UPS by SNMP JP 100V/apc.battery.runtime,5m)<{$UPS.RUNTIME.MIN.WARN}*60` | Average |
| APC UPS: Battery temperature is high (over {$UPS.TEMP.MAX.WARN}C) | `min(/APC Smart-UPS by SNMP JP 100V/apc.battery.temperature,5m)>{$UPS.TEMP.MAX.WARN}`<br>recovery: `max(/APC Smart-UPS by SNMP JP 100V/apc.battery.temperature,5m)<={$UPS.TEMP.MAX.WARN}-2` | Warning |
| APC UPS: Input voltage is low (under {$POWER.VOLT.LOW.WARN}V) | `max(/APC Smart-UPS by SNMP JP 100V/apc.input.voltage,3m)<{$POWER.VOLT.LOW.WARN}`<br>recovery: `min(/APC Smart-UPS by SNMP JP 100V/apc.input.voltage,3m)>={$POWER.VOLT.LOW.WARN}+{$POWER.VOLT.HYST}` | Warning |
| APC UPS: Input voltage is high (over {$POWER.VOLT.HIGH.WARN}V) | `min(/APC Smart-UPS by SNMP JP 100V/apc.input.voltage,3m)>{$POWER.VOLT.HIGH.WARN}`<br>recovery: `max(/APC Smart-UPS by SNMP JP 100V/apc.input.voltage,3m)<={$POWER.VOLT.HIGH.WARN}-{$POWER.VOLT.HYST}` | Warning |
| APC UPS: Input frequency is out of range ({$POWER.FREQ.1} or {$POWER.FREQ.2} Hz, tolerance {$POWER.FREQ.TOL}) | `(avg(/APC Smart-UPS by SNMP JP 100V/apc.input.frequency,3m)<{$POWER.FREQ.1}-{$POWER.FREQ.TOL} or avg(/APC Smart-UPS by SNMP JP 100V/apc.input.frequency,3m)>{$POWER.FREQ.1}+{$POWER.FREQ.TOL}) and (avg(/APC Smart-UPS by SNMP JP 100V/apc.input.frequency,3m)<{$POWER.FREQ.2}-{$POWER.FREQ.TOL} or avg(/APC Smart-UPS by SNMP JP 100V/apc.input.frequency,3m)>{$POWER.FREQ.2}+{$POWER.FREQ.TOL})` | Warning |
| APC UPS: Running on battery | `last(/APC Smart-UPS by SNMP JP 100V/apc.output.status)=3 or last(/APC Smart-UPS by SNMP JP 100V/apc.output.status)=15` | High |
| APC UPS: Output is in an abnormal state (bypass, off, fault) | `last(/APC Smart-UPS by SNMP JP 100V/apc.output.status)<>2 and last(/APC Smart-UPS by SNMP JP 100V/apc.output.status)<>3 and last(/APC Smart-UPS by SNMP JP 100V/apc.output.status)<>4 and last(/APC Smart-UPS by SNMP JP 100V/apc.output.status)<>12 and last(/APC Smart-UPS by SNMP JP 100V/apc.output.status)<>13 and last(/APC Smart-UPS by SNMP JP 100V/apc.output.status)<>15` | Average |
| APC UPS: Output voltage is low (under {$POWER.VOLT.LOW.WARN}V) | `max(/APC Smart-UPS by SNMP JP 100V/apc.output.voltage,3m)<{$POWER.VOLT.LOW.WARN}`<br>recovery: `min(/APC Smart-UPS by SNMP JP 100V/apc.output.voltage,3m)>={$POWER.VOLT.LOW.WARN}+{$POWER.VOLT.HYST}` | Warning |
| APC UPS: Output voltage is high (over {$POWER.VOLT.HIGH.WARN}V) | `min(/APC Smart-UPS by SNMP JP 100V/apc.output.voltage,3m)>{$POWER.VOLT.HIGH.WARN}`<br>recovery: `max(/APC Smart-UPS by SNMP JP 100V/apc.output.voltage,3m)<={$POWER.VOLT.HIGH.WARN}-{$POWER.VOLT.HYST}` | Warning |
| APC UPS: Output frequency is out of range ({$POWER.FREQ.1} or {$POWER.FREQ.2} Hz, tolerance {$POWER.FREQ.TOL}) | `(avg(/APC Smart-UPS by SNMP JP 100V/apc.output.frequency,3m)<{$POWER.FREQ.1}-{$POWER.FREQ.TOL} or avg(/APC Smart-UPS by SNMP JP 100V/apc.output.frequency,3m)>{$POWER.FREQ.1}+{$POWER.FREQ.TOL}) and (avg(/APC Smart-UPS by SNMP JP 100V/apc.output.frequency,3m)<{$POWER.FREQ.2}-{$POWER.FREQ.TOL} or avg(/APC Smart-UPS by SNMP JP 100V/apc.output.frequency,3m)>{$POWER.FREQ.2}+{$POWER.FREQ.TOL})` | Warning |
| APC UPS: Output load is high (over {$UPS.LOAD.MAX.WARN}% for 5m) | `min(/APC Smart-UPS by SNMP JP 100V/apc.output.load,5m)>{$UPS.LOAD.MAX.WARN}` | Average |
| APC UPS: Self-test failed | `last(/APC Smart-UPS by SNMP JP 100V/apc.selftest.result)=2` | Average |

## Dashboard

The template carries the dashboard **APC Smart-UPS** (Monitoring > Hosts > Dashboards, per host):

- Page **Battery and load**: Battery status, Output status, Battery replace indicator, Self-test result, Battery charge, Output load, Input voltage (100 V), Estimated runtime, Battery temperature, Last transfer cause, Battery last replaced, Battery charge and runtime, Output load and current, Input and output voltage, Input and output frequency, Battery voltage, Battery temperature, Current problems

## Value maps

`APC battery status`, `APC battery replace indicator`, `APC line fail cause`, `APC output status`, `APC self-test result`

## License

MIT, see the repository `LICENSE`.
