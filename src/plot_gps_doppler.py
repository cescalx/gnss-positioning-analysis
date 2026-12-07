from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from pyrtcm import RTCMReader
import numpy as np

# Project directories
PROJECT_DIR = Path(__file__).resolve().parent.parent
INPUT_FILE = PROJECT_DIR / "data" / "rtcm_test_2.bin"
FIGURES_DIR = PROJECT_DIR / "figures"
FIGURES_DIR.mkdir(exist_ok=True)

# Physical constants
C = 299792458.0

FREQUENCIES = {
    "1C": 1575.42e6,  # GPS L1 C/A
    "5Q": 1176.45e6,  # GPS L5 Q
}

TARGET_SATELLITE = 18

observations = []

with open(INPUT_FILE, "rb") as stream:

    reader = RTCMReader(stream, quitonerror=0)

    for _, message in reader:

        if message is None or message.identity != "1077":
            continue

        # Satellite ordering follows the MSM satellite mask.
        satellites = sorted({
            int(getattr(message, field))
            for field in vars(message)
            if field.startswith("CELLPRN_")
        })

        rough_rates = {
            satellite: getattr(message, f"DF399_{i:02d}", None)
            for i, satellite in enumerate(satellites, start=1)
        }

        # GPS epoch time from RTCM MSM header (milliseconds)
        epoch_ms = getattr(message, "DF004", None)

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

            fine_rate = getattr(
                message, f"DF404_{suffix}", None
            )

            if signal not in FREQUENCIES:
                continue

            rough_rate = rough_rates.get(TARGET_SATELLITE)

            if rough_rate is None or fine_rate is None:
                continue

            # Total phase-range rate (m/s)
            range_rate = rough_rate + fine_rate

            # Convert phase-range rate to Doppler (Hz)
            doppler = (
                -range_rate * FREQUENCIES[signal] / C
            )

            observations.append({
                "epoch_ms": epoch_ms,
                "signal": signal,
                "doppler_hz": doppler,
                "range_rate_m_s": range_rate
            })

# Convert observations to DataFrame
df = pd.DataFrame(observations)

if df.empty:
    raise RuntimeError("No GPS 18 observations found.")

# Relative time in seconds
df["time_s"] = (
    df["epoch_ms"] - df["epoch_ms"].min()
) / 1000

# Save extracted measurements
csv_output = PROJECT_DIR / "data" / "gps18_doppler.csv"
df.to_csv(csv_output, index=False)

print("\nGPS 18 DOPPLER ANALYSIS")
print("------------------------")
print("Total observations:", len(df))

print("\nDoppler statistics:")
print(
    df.groupby("signal")["doppler_hz"]
    .agg(["count", "min", "max", "mean"])
    .round(2)
)

# Plot
plt.figure(figsize=(11, 6))

for signal, label in [
    ("1C", "GPS L1"),
    ("5Q", "GPS L5")
]:
    subset = df[df["signal"] == signal]

    plt.plot(
        subset["time_s"],
        subset["doppler_hz"],
        marker="o",
        markersize=3,
        linewidth=1.5,
        label=label
    )

plt.title("Measured GPS 18 Doppler Shift — L1 vs L5")
plt.xlabel("Time since first observation (s)")
plt.ylabel("Doppler shift (Hz)")
plt.grid(alpha=0.3)
plt.legend()
plt.tight_layout()

figure_output = FIGURES_DIR / "gps18_doppler.png"

plt.savefig(figure_output, dpi=300)
plt.show()

print("\nCSV saved to:", csv_output)
print("Graph saved to:", figure_output)



print("\nGPS 18 DOPPLER RATE ANALYSIS")
print("--------------------------------")

plt.figure(figsize=(11, 6))

for signal, label in [
    ("1C", "GPS L1"),
    ("5Q", "GPS L5")
]:
    subset = df[df["signal"] == signal].sort_values("time_s")

    time = subset["time_s"].to_numpy()
    doppler = subset["doppler_hz"].to_numpy()

    # Fit a straight line: Doppler = rate × time + intercept
    rate, intercept = np.polyfit(time, doppler, 1)

    print(f"\n{label}")
    print(f"Doppler rate: {rate:.4f} Hz/s")
    print(f"Initial fitted Doppler: {intercept:.2f} Hz")

    # Plot actual measurements
    plt.scatter(
        time,
        doppler,
        s=20,
        label=f"{label} measurements"
    )

    # Plot fitted trend
    plt.plot(
        time,
        rate * time + intercept,
        linestyle="--",
        label=f"{label} fit ({rate:+.3f} Hz/s)"
    )

plt.title("GPS 18 Doppler Rate — L1 vs L5")
plt.xlabel("Time since first observation (s)")
plt.ylabel("Doppler shift (Hz)")
plt.grid(alpha=0.3)
plt.legend()
plt.tight_layout()

output = FIGURES_DIR / "gps18_doppler_rate.png"

plt.savefig(output, dpi=300)
plt.show()

print("\nGraph saved to:", output)