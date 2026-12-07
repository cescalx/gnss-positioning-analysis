from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from pyrtcm import RTCMReader

PROJECT_DIR = Path(__file__).resolve().parent.parent
INPUT_FILE = PROJECT_DIR / "data" / "rtcm_test_2.bin"

FIGURES_DIR = PROJECT_DIR / "figures"
FIGURES_DIR.mkdir(exist_ok=True)

C = 299792458.0
TARGET_SATELLITE = 18

FREQUENCIES = {
    "1C": 1575.42e6,  # GPS L1
    "5Q": 1176.45e6,  # GPS L5
}

observations = []

with open(INPUT_FILE, "rb") as stream:
    reader = RTCMReader(stream, quitonerror=0)

    for _, message in reader:

        if message is None or message.identity != "1077":
            continue

        epoch_ms = getattr(message, "DF004", None)

        if epoch_ms is None:
            continue

        # Satellite-level measurements follow MSM satellite-mask order.
        satellites = sorted({
            int(value)
            for field, value in vars(message).items()
            if field.startswith("CELLPRN_")
        })

        if TARGET_SATELLITE not in satellites:
            continue

        satellite_index = satellites.index(TARGET_SATELLITE) + 1
        satellite_suffix = f"{satellite_index:02d}"

        integer_ms = getattr(
            message, f"DF397_{satellite_suffix}", None
        )
        fractional_ms = getattr(
            message, f"DF398_{satellite_suffix}", None
        )
        rough_rate = getattr(
            message, f"DF399_{satellite_suffix}", None
        )

        if any(
            value is None
            for value in (integer_ms, fractional_ms, rough_rate)
        ):
            continue

        rough_range_ms = integer_ms + fractional_ms

        for i in range(1, 100):
            suffix = f"{i:02d}"

            satellite = getattr(
                message, f"CELLPRN_{suffix}", None
            )

            if satellite is None:
                break

            if int(satellite) != TARGET_SATELLITE:
                continue

            signal = getattr(
                message, f"CELLSIG_{suffix}", None
            )

            fine_phase = getattr(
                message, f"DF406_{suffix}", None
            )
            fine_rate = getattr(
                message, f"DF404_{suffix}", None
            )

            if (
                signal not in FREQUENCIES
                or fine_phase is None
                or fine_rate is None
            ):
                continue

            frequency = FREQUENCIES[signal]
            wavelength = C / frequency

            # Reconstruct phase-range observable.
            phase_range_m = (
                rough_range_ms + fine_phase
            ) * 1e-3 * C

            phase_cycles = phase_range_m / wavelength

            # Doppler derived from phase-range rate.
            range_rate = rough_rate + fine_rate
            doppler_hz = -range_rate / wavelength

            observations.append({
                "epoch_ms": epoch_ms,
                "signal": signal,
                "phase_cycles": phase_cycles,
                "doppler_hz": doppler_hz,
            })

df = pd.DataFrame(observations)

if df.empty:
    raise RuntimeError("No GPS 18 measurements found.")

plt.figure(figsize=(11, 6))

print("\nCARRIER PHASE VS DOPPLER")
print("----------------------------")

for signal, label in [
    ("1C", "GPS L1"),
    ("5Q", "GPS L5"),
]:
    subset = (
        df[df["signal"] == signal]
        .sort_values("epoch_ms")
        .drop_duplicates("epoch_ms")
        .copy()
    )

    if len(subset) < 2:
        print(f"{label}: insufficient observations")
        continue

    time_s = subset["epoch_ms"].to_numpy() / 1000
    phase = subset["phase_cycles"].to_numpy()
    doppler = subset["doppler_hz"].to_numpy()

    dt = np.diff(time_s)

    # Ignore non-consecutive or invalid observation intervals.
    valid = (dt > 0) & (dt <= 2)

    # Average phase-derived Doppler over each interval.
    phase_doppler = -np.diff(phase) / dt

    # Compare against the average receiver-reported Doppler
    # at the two ends of the interval.
    reported_doppler = (
        doppler[:-1] + doppler[1:]
    ) / 2

    time_mid = (
        time_s[:-1] + time_s[1:]
    ) / 2

    time_mid = time_mid[valid]
    phase_doppler = phase_doppler[valid]
    reported_doppler = reported_doppler[valid]

    if len(time_mid) == 0:
        print(f"{label}: no valid consecutive epochs")
        continue

    error = phase_doppler - reported_doppler

    print(f"\n{label}")
    print("Intervals:", len(error))
    print(
        f"Mean phase-derived Doppler: "
        f"{np.mean(phase_doppler):.2f} Hz"
    )
    print(
        f"Mean rate-derived Doppler: "
        f"{np.mean(reported_doppler):.2f} Hz"
    )
    print(
        f"Difference RMSE: "
        f"{np.sqrt(np.mean(error**2)):.2f} Hz"
    )

    relative_time = time_mid - df["epoch_ms"].min() / 1000

    plt.plot(
        relative_time,
        phase_doppler,
        marker="o",
        markersize=3,
        label=f"{label}: phase-derived",
    )

    plt.plot(
        relative_time,
        reported_doppler,
        linestyle="--",
        label=f"{label}: rate-derived",
    )

plt.title("GPS 18 — Carrier-Phase and Doppler Consistency")
plt.xlabel("Time since first observation (s)")
plt.ylabel("Doppler shift (Hz)")
plt.grid(alpha=0.3)
plt.legend()
plt.tight_layout()

OUTPUT = FIGURES_DIR / "gps18_phase_doppler_comparison.png"

plt.savefig(OUTPUT, dpi=300)
plt.show()

print("\nGraph saved to:", OUTPUT)
