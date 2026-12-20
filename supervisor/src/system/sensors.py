"""The host's temperature sensors: the one temperature that the dashboard shows, the host's CPU or
SoC (ADR-0346), and the groups that the API lists.

The stats message of `/ws/v1/events` (`cpu.temperature`) takes it from `cpu_temperature`;
`/api/v1/system/temperatures` lists every sensor. Both read the groups of `sensor_groups`, without
the readings that are no temperature, and the API's thresholds pass through `limit` (ADR-0529).
"""
from typing import Any

import psutil

# No part has a limit above this, in degrees Celsius. An NVMe drive reports a threshold that nobody
# set as FFFFh kelvin, the NVMe specification's default for its sensors other than the Composite,
# which the kernel gives as 65261.85 degrees (ADR-0529).
HIGHEST_LIMIT = 200.0

# The sensor groups of a CPU or SoC, as psutil names them, in order of preference, each with the
# labels of the readings that stand for the whole chip, in order of preference; a group without
# labels here, or without a reading of one of them, gives its first reading. psutil names a group
# after its hwmon device; the kernel names the hwmon device of a thermal zone after the zone, with
# "_" for "-" (soc-thermal is soc_thermal). On a host without hwmon psutil names the groups after
# the thermal zones themselves, so a name is compared with "-" read as "_".
CPU_SENSORS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("coretemp", ("Package id 0",)),  # Intel
    # AMD. On the Ryzen X CPUs of the first two generations and the Threadripper 1000 and 2000,
    # Tctl is the die's temperature plus an offset of 10 to 27 degrees, and k10temp also lists
    # Tdie, the die's own. Elsewhere Tctl alone is listed, and it is the die's temperature.
    ("k10temp", ("Tdie", "Tctl")),
    ("cpu_thermal", ()),  # Raspberry Pi, Allwinner, Amlogic, RK3399 and other ARM boards
    ("soc_thermal", ()),  # RK3588 under Rockchip's kernel: the sensor of the whole chip
    ("package_thermal", ()),  # RK3588 under the mainline kernel: the same sensor
    # SpacemiT K1 (Banana Pi BPI-F3) under the vendor's drivers (Armbian's current-spacemit
    # kernel): the first of the CPU's two clusters; top_thermal and gpu_thermal are the rest of the
    # chip (ADR-0370).
    ("cluster0_thermal", ()),
)


def is_stub(group: str, current: float) -> bool:
    """Whether a reading is a firmware's stand-in, no temperature: an ACPI thermal zone (acpitz)
    that reads exactly 0 degrees, as the BIOS of a Qotom Q20321G9 answers idle and at a full load
    of the CPU (ADR-0529)."""
    return group == "acpitz" and current == 0.0


def limit(value: float | None) -> float | None:
    """A driver's threshold in degrees Celsius, or None for one it gives as 0 or less, or above
    HIGHEST_LIMIT: no limit (ADR-0529)."""
    return value if value is not None and 0 < value <= HIGHEST_LIMIT else None


def sensor_groups() -> dict[str, list[Any]]:
    """psutil's sensor groups by name, with their readings in its order, but the stubs (is_stub);
    a group left without a reading is left out. Raises what psutil raises (it has no
    sensors_temperatures on macOS)."""
    groups = {}
    for name, readings in psutil.sensors_temperatures().items():
        kept = [reading for reading in readings if not is_stub(name, reading.current)]
        if kept:
            groups[name] = kept
    return groups


def cpu_temperature() -> float | None:
    """The temperature of the host's CPU or SoC in degrees Celsius: the reading of the first group
    of CPU_SENSORS that sensor_groups lists; on a host without one, the first reading of its first
    group, which may be another chip's or a disk's. None on a host without sensors, or when they
    cannot be read."""
    try:
        groups = {name.replace("-", "_"): readings for name, readings in sensor_groups().items()}
    except Exception:
        return None
    for name, labels in CPU_SENSORS:
        readings = groups.get(name)
        if readings:
            labelled = (r for label in labels for r in readings if r.label == label)
            return next(labelled, readings[0]).current
    return next((readings[0].current for readings in groups.values()), None)
