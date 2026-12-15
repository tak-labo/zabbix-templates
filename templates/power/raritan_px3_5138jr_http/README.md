# Raritan PX3-5138JR by HTTP

Raritan PX3-5138JR PDU (100 V, 15 A, 8 outlets) read over HTTPS from the PDU's built-in Prometheus endpoint `/cgi-bin/dump_prometheus.cgi`: one HTTP agent item fetches the metrics, dependent items pick the values with Prometheus pattern preprocessing, and the outlets are discovered with Prometheus-to-JSON low-level discovery. Inlet power, current (against the rating the PDU reports), voltage, power factor, frequency and energy, plus per-outlet state, current, voltage, power and energy.

Zabbix version: 8.0 (export format 8.0).

## Tested with

- Raritan PX3-5138JR, firmware 4.3.13.5, Zabbix 8.0. The template is fixed to this model (inlet `I1`, 15 A rating).

## Setup

1. On the PDU create a read-only role and user (for example a role with the `viewEverything` privilege only, and a user with that role) and make sure the user is enabled.
2. Import `template_raritan_px3_5138jr_http.yaml` (Data collection > Templates > Import).
3. Create a host with an interface that carries the PDU's address (the item uses `{HOST.CONN}`) and link `Raritan PX3-5138JR by HTTP`.
4. Set the host macros `{$RARITAN.USER}` and `{$RARITAN.PASSWORD}` (secret macro).

TLS is not verified (peer verification is off on the master item) because these PDUs ship a factory demo certificate; turn *SSL verify peer* on if you install a certificate your Zabbix server trusts.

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
| `{$PDU.CURRENT.WARN.PCT}` | `80` | Warning at this percentage of the rated current the PDU reports (80 % of 15 A = 12 A) |
| `{$PDU.CURRENT.CRIT.PCT}` | `95` | High-severity problem at this percentage of the rated current |
| `{$RARITAN.USER}` | `monitoring` | Read-only PDU user (role with viewEverything), see network/raritan.yml |
| `{$RARITAN.PASSWORD}` | (secret, set on the host) | Password of that user: set it as a secret macro on the host |

The defaults are for **Japan: 100 V mains at 50 Hz (east) or 60 Hz (west)**. A voltage problem is raised below `{$POWER.VOLT.LOW.WARN}` or above `{$POWER.VOLT.HIGH.WARN}` and recovers only `{$POWER.VOLT.HYST}` volts inside the limit (hysteresis). A frequency problem is raised when the frequency is outside both `{$POWER.FREQ.1}` and `{$POWER.FREQ.2}` by more than `{$POWER.FREQ.TOL}` Hz. For other mains (for example 200 V or 230 V/50 Hz) change these macros on the template or per host, e.g. `{$POWER.VOLT.LOW.WARN}`=207 and `{$POWER.VOLT.HIGH.WARN}`=253 for 230 V; `{$POWER.VOLT.NOMINAL}` is informational. Every threshold is a macro, so no trigger has to be edited.

## Items

| Name | Key | Unit |
|---|---|---|
| Prometheus metrics (HTTPS) | `raritan.prom.raw` |  |
| Model | `raritan.prom.model` |  |
| Firmware | `raritan.prom.firmware` |  |
| Inlet: rated current | `raritan.prom.inlet.rating` | A |
| Inlet: current | `raritan.prom.inlet.current` | A |
| Inlet: voltage | `raritan.prom.inlet.voltage` | V |
| Inlet: active power | `raritan.prom.inlet.power` | W |
| Inlet: apparent power | `raritan.prom.inlet.apparent_power` | VA |
| Inlet: power factor | `raritan.prom.inlet.power_factor` |  |
| Inlet: frequency | `raritan.prom.inlet.frequency` | Hz |
| Inlet: active energy | `raritan.prom.inlet.energy` | Wh |

### Outlet discovery (item prototypes)

| Name | Key | Unit |
|---|---|---|
| Outlet {#OUTLET} {#ONAME}: switched on | `raritan.prom.outlet.state[{#OUTLET}]` |  |
| Outlet {#OUTLET} {#ONAME}: current | `raritan.prom.outlet.current[{#OUTLET}]` | A |
| Outlet {#OUTLET} {#ONAME}: voltage | `raritan.prom.outlet.voltage[{#OUTLET}]` | V |
| Outlet {#OUTLET} {#ONAME}: active power | `raritan.prom.outlet.power[{#OUTLET}]` | W |
| Outlet {#OUTLET} {#ONAME}: active energy | `raritan.prom.outlet.energy[{#OUTLET}]` | Wh |

## Triggers

| Name | Expression | Severity |
|---|---|---|
| Raritan PDU: No metrics for {$POWER.NODATA} (HTTP failure, wrong credentials or PDU down) | `nodata(/Raritan PX3-5138JR by HTTP/raritan.prom.raw,{$POWER.NODATA})=1` | High |
| Raritan PDU: Inlet current is high (over {$PDU.CURRENT.WARN.PCT}% of the rating) | `min(/Raritan PX3-5138JR by HTTP/raritan.prom.inlet.current,5m)>last(/Raritan PX3-5138JR by HTTP/raritan.prom.inlet.rating)*{$PDU.CURRENT.WARN.PCT}/100` | Warning |
| Raritan PDU: Inlet current is close to the rating (over {$PDU.CURRENT.CRIT.PCT}%) | `min(/Raritan PX3-5138JR by HTTP/raritan.prom.inlet.current,1m)>last(/Raritan PX3-5138JR by HTTP/raritan.prom.inlet.rating)*{$PDU.CURRENT.CRIT.PCT}/100` | High |
| Raritan PDU: Inlet voltage is low (under {$POWER.VOLT.LOW.WARN}V) | `max(/Raritan PX3-5138JR by HTTP/raritan.prom.inlet.voltage,3m)<{$POWER.VOLT.LOW.WARN}`<br>recovery: `min(/Raritan PX3-5138JR by HTTP/raritan.prom.inlet.voltage,3m)>={$POWER.VOLT.LOW.WARN}+{$POWER.VOLT.HYST}` | Warning |
| Raritan PDU: Inlet voltage is high (over {$POWER.VOLT.HIGH.WARN}V) | `min(/Raritan PX3-5138JR by HTTP/raritan.prom.inlet.voltage,3m)>{$POWER.VOLT.HIGH.WARN}`<br>recovery: `max(/Raritan PX3-5138JR by HTTP/raritan.prom.inlet.voltage,3m)<={$POWER.VOLT.HIGH.WARN}-{$POWER.VOLT.HYST}` | Warning |
| Raritan PDU: Inlet frequency is out of range ({$POWER.FREQ.1} or {$POWER.FREQ.2} Hz, tolerance {$POWER.FREQ.TOL}) | `(avg(/Raritan PX3-5138JR by HTTP/raritan.prom.inlet.frequency,3m)<{$POWER.FREQ.1}-{$POWER.FREQ.TOL} or avg(/Raritan PX3-5138JR by HTTP/raritan.prom.inlet.frequency,3m)>{$POWER.FREQ.1}+{$POWER.FREQ.TOL}) and (avg(/Raritan PX3-5138JR by HTTP/raritan.prom.inlet.frequency,3m)<{$POWER.FREQ.2}-{$POWER.FREQ.TOL} or avg(/Raritan PX3-5138JR by HTTP/raritan.prom.inlet.frequency,3m)>{$POWER.FREQ.2}+{$POWER.FREQ.TOL})` | Warning |

## Dashboard

The template carries the dashboard **Raritan PDU** (Monitoring > Hosts > Dashboards, per host):

- Page **Inlet**: Active power, Apparent power, Power factor, Active energy, Current (rated 15 A), Voltage (100 V), Frequency, Active and apparent power, Current, Voltage, Frequency, Power factor, Active energy, Model, Firmware, Current problems
- Page **Outlets**: Outlet power, Outlet current, Outlet switched on, Outlet active energy

## Value maps

`Raritan outlet state`

## License

MIT, see the repository `LICENSE`.
