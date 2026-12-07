import csv
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data"
FIGURES_DIR = PROJECT_DIR / "figures"

FIGURES_DIR.mkdir(exist_ok=True)

# Find latest NMEA recording
files = sorted(DATA_DIR.glob("raw_nmea_*.csv"))

if not files:
    raise FileNotFoundError("No NMEA recording found.")

input_file = files[-1]

records = []

def nmea_to_degrees(value, hemisphere):
    """Convert NMEA latitude/longitude to decimal degrees."""
    coordinate = float(value)
    degrees = int(coordinate / 100)
    minutes = coordinate - degrees * 100

    result = degrees + minutes / 60

    if hemisphere in ("S", "W"):
        result = -result

    return result


with open(input_file, newline="") as file:
    reader = csv.DictReader(file)

    for row in reader:
        sentence = row["nmea_sentence"]

        if not sentence.startswith("$GNGGA"):
            continue

        fields = sentence.split("*")[0].split(",")

        try:
            latitude = nmea_to_degrees(fields[2], fields[3])
            longitude = nmea_to_degrees(fields[4], fields[5])

            fix_quality = int(fields[6])
            satellites = int(fields[7])
            hdop = float(fields[8])

        except (ValueError, IndexError):
            continue

        records.append({
            "timestamp_utc": row["timestamp_utc"],
            "latitude": latitude,
            "longitude": longitude,
            "fix_quality": fix_quality,
            "satellites": satellites,
            "hdop": hdop,
        })


df = pd.DataFrame(records)

if df.empty:
    raise ValueError("No valid GGA observations found.")

df["timestamp_utc"] = pd.to_datetime(
    df["timestamp_utc"], utc=True
)

df = df.sort_values("timestamp_utc")

# Use the mean position as a reference
mean_lat = df["latitude"].mean()
mean_lon = df["longitude"].mean()

# Convert coordinate differences into metres
lat_to_m = 111320
lon_to_m = 111320 * __import__("math").cos(
    __import__("math").radians(mean_lat)
)

df["north_error_m"] = (
    df["latitude"] - mean_lat
) * lat_to_m

df["east_error_m"] = (
    df["longitude"] - mean_lon
) * lon_to_m

df["horizontal_error_m"] = (
    df["north_error_m"] ** 2
    + df["east_error_m"] ** 2
) ** 0.5

# Save processed data
output_file = DATA_DIR / "fix_quality_analysis.csv"
df.to_csv(output_file, index=False)

print("\nGNSS POSITIONING QUALITY ANALYSIS")
print("--------------------------------")

print(f"Number of fixes: {len(df)}")
print(f"Mean satellites: {df['satellites'].mean():.2f}")
print(f"Mean HDOP: {df['hdop'].mean():.2f}")

print(
    f"95th percentile horizontal scatter: "
    f"{df['horizontal_error_m'].quantile(0.95):.2f} m"
)

print(
    f"Correlation (HDOP vs horizontal scatter): "
    f"{df['hdop'].corr(df['horizontal_error_m']):.3f}"
)

# Plot 1: Satellite count and HDOP
fig, ax1 = plt.subplots(figsize=(10, 6))

ax1.plot(
    df["timestamp_utc"],
    df["satellites"],
    label="Satellites",
)

ax1.set_xlabel("Time (UTC)")
ax1.set_ylabel("Satellites used")

ax2 = ax1.twinx()

ax2.plot(
    df["timestamp_utc"],
    df["hdop"],
    linestyle="--",
    label="HDOP",
)

ax2.set_ylabel("HDOP")

plt.title("Satellite Count and HDOP Over Time")
fig.tight_layout()

plt.savefig(
    FIGURES_DIR / "satellites_hdop_over_time.png",
    dpi=300
)

plt.show()

# Plot 2: HDOP vs horizontal scatter
plt.figure(figsize=(9, 6))

plt.scatter(
    df["hdop"],
    df["horizontal_error_m"],
    alpha=0.6,
)

plt.xlabel("HDOP")
plt.ylabel("Horizontal distance from mean position (m)")
plt.title("HDOP vs Horizontal Position Scatter")

plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(
    FIGURES_DIR / "hdop_vs_position_scatter.png",
    dpi=300
)

plt.show()

print(f"\nSaved processed data to: {output_file}")