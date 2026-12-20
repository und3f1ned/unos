---
status: accepted
date: 2026-12-20
area: system
decided-by: agent
---

# ADR-0529: The temperature API leaves out an ACPI zone at 0 degrees and thresholds above 200 degrees

## Context

On a Qotom Q20321G9 (Atom C3558R) with Debian 13, tested on 2026-12-20 for the owner, who wants
to see the temperature of every part, `GET /api/v1/system/temperatures` listed two values that
are no temperature of any part: the BIOS's ACPI thermal zone (`acpitz`) reads 0 °C idle and at a
full load of the CPU, and the NVMe drive's Sensor 1 and Sensor 2 (an SK hynix BC501) had a high
and a critical threshold of 65261.85 °C. The drive reports a threshold that nobody set as FFFFh
kelvin, the NVMe specification's default for its sensors other than the Composite. The kernel gives
it as 65261.85 °C. psutil copies `high` into `critical` where hwmon has no `crit` file, as for these
sensors. On a host without a CPU sensor that `CPU_SENSORS` knows (ADR-0346), the dashboard would
also show such a zone's 0 °C.

## Decision

- `supervisor/src/system/sensors.py` holds both rules. `is_stub` treats an `acpitz` reading of
  exactly 0.0 °C as the firmware's stand-in, and `sensor_groups()` gives psutil's groups without
  those readings. A group left with no reading is dropped. `cpu_temperature()` (the dashboard) and
  `GET /api/v1/system/temperatures` both read `sensor_groups()`.
- `limit()` turns a threshold of 0 or less, or one above `HIGHEST_LIMIT` (200 °C), into null.
  The endpoint passes both `high` and `critical` through it, since psutil's `critical` can be a
  copy of `high`. No part has a thermal limit at 200 °C: automotive and power parts stop at 150
  to 175 °C, and the CPUs, disks and memory of a NAS lower.
- An unlabelled reading is named `Sensor <n>`, with n counting the readings that the group lists,
  from 0. A dropped stub therefore moves the numbers of the readings after it, and the
  `TemperatureSensor` model's `label` field says so.
- Tests in `supervisor/tests/test_system.py`:
  - `TestTemperatures`: an unset NVMe threshold becomes null, while 200 °C itself is kept; a stub
    zone is left out while a real one stays; and another driver's 0 °C stays;
  - `TestDashboardTemperature`: the `acpi-zone-left-at-0` case.

## Consequences

- A real ACPI zone that reads exactly 0.0 °C is not listed. A part inside a running host does not
  sit at the freezing point.
- The rule is narrow. A stub of another driver, or a constant reading other than 0, still shows
  until a host shows it and it joins `is_stub`.
- The web UI still shows only the CPU's temperature and each disk's (System has no page that lists
  the sensors, ADR-0346). Showing every sensor with its limits is `system.temperatures-page` in
  `feature-list.json`.

## Considered options

- Matching the NVMe sentinel exactly (65261.85 °C): just as simple, but blind to another driver's
  sentinel of the same kind.
- Showing the stub zone with a null `current`: the reading means nothing, and the API's
  `current` is required.
