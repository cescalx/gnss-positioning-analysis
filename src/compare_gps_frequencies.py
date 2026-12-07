import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data"
FIGURES_DIR = PROJECT_DIR / "figures"
FIGURES_DIR.mkdir(exist_ok=True)

# Use the complete 15-minute outdoor recording
file = DATA_DIR / "raw_nmea_20261011_203635.csv"

df = pd.read_csv(file)
df = df[df["message_type"] == "GPGSV"].copy()

observations = []

for _, row in df.iterrows():

    sentence = row["nmea_sentence"]

    # Remove checksum
    sentence = sentence.split("*")[0]
    fields = sentence.split(",")

    # Signal ID is the final field
    signal_id = fields[-1]

    if signal_id not in ["1", "8"]:
        continue

    frequency = "L1" if signal_id == "1" else "L5"

    # Satellite information starts at field 4
    satellite_fields = fields[4:-1]

    for i in range(0, len(satellite_fields), 4):

        group = satellite_fields[i:i+4]

        if len(group) != 4:
            continue

        satellite_id, elevation, azimuth, cn0 = group

        if not satellite_id or not cn0:
            continue

        observations.append({
            "timestamp": row["timestamp_utc"],
            "satellite": satellite_id,
            "frequency": frequency,
            "cn0": float(cn0)
        })

signals = pd.DataFrame(observations)

print("\nGPS DUAL-FREQUENCY ANALYSIS")
print("--------------------------------")
print("Total signal observations:", len(signals))

summary = (
    signals.groupby(["satellite", "frequency"])["cn0"]
    .agg(["count", "mean"])
    .round(2)
)

print("\nSatellite signal summary:")
print(summary.to_string())

# Compare average signal strength for satellites
# observed on both frequencies
comparison = (
    signals.groupby(["satellite", "frequency"])["cn0"]
    .mean()
    .unstack()
    .dropna()
)

comparison.plot(
    kind="bar",
    figsize=(12, 6),
    width=0.8
)

plt.title("GPS L1 vs L5 Signal Strength by Satellite")
plt.xlabel("GPS Satellite ID")
plt.ylabel("Mean C/N₀ (dB-Hz)")
plt.xticks(rotation=0)
plt.grid(axis="y", alpha=0.3)
plt.tight_layout()

output = FIGURES_DIR / "gps_l1_l5_comparison.png"
plt.savefig(output, dpi=300)
plt.show()

print("\nGraph saved to:", output)