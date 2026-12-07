import csv
from pathlib import Path
from collections import Counter

# Project folders
PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data"

# Find latest raw NMEA recording
files = sorted(DATA_DIR.glob("raw_nmea_*.csv"))

if not files:
    raise FileNotFoundError("No raw NMEA recording found.")

input_file = files[-1]
output_file = DATA_DIR / "satellite_signals.csv"

constellations = {
    "GP": "GPS",
    "GL": "GLONASS",
    "GA": "Galileo",
    "GB": "BeiDou",
    "GQ": "QZSS",
}

measurements = []
signal_counts = Counter()

with open(input_file, newline="") as file:
    reader = csv.DictReader(file)

    for row in reader:
        sentence = row["nmea_sentence"]

        if not sentence.startswith("$"):
            continue

        if sentence[3:6] != "GSV":
            continue

        constellation = constellations.get(sentence[1:3])

        if constellation is None:
            continue

        # Remove NMEA checksum
        fields = sentence.split("*")[0].split(",")

        # First four fields:
        # Message type, total messages, message number, satellites in view
        #
        # Last field: NMEA signal identifier
        # Intermediate fields: satellite observations

        if len(fields) < 5:
            continue

        signal_id = fields[-1]

        satellite_fields = fields[4:-1]

        for i in range(0, len(satellite_fields) - 3, 4):

            satellite_id = satellite_fields[i]
            elevation = satellite_fields[i + 1]
            azimuth = satellite_fields[i + 2]
            cn0 = satellite_fields[i + 3]

            if not all([satellite_id, elevation, azimuth, cn0]):
                continue

            try:
                elevation = float(elevation)
                azimuth = float(azimuth)
                cn0 = float(cn0)
            except ValueError:
                continue

            measurements.append({
                "timestamp_utc": row["timestamp_utc"],
                "constellation": constellation,
                "satellite_id": satellite_id,
                "signal_id": signal_id,
                "elevation_deg": elevation,
                "azimuth_deg": azimuth,
                "cn0_dbhz": cn0,
            })

            signal_counts[(constellation, signal_id)] += 1

# Save extracted measurements
with open(output_file, "w", newline="") as file:

    writer = csv.DictWriter(
        file,
        fieldnames=[
            "timestamp_utc",
            "constellation",
            "satellite_id",
            "signal_id",
            "elevation_deg",
            "azimuth_deg",
            "cn0_dbhz",
        ],
    )

    writer.writeheader()
    writer.writerows(measurements)

print("\nGNSS SIGNAL IDENTIFICATION")
print("--------------------------------")
print(f"Input file: {input_file.name}")
print(f"Total observations: {len(measurements)}")

print("\nSignals detected:")

for (constellation, signal_id), count in sorted(signal_counts.items()):
    print(
        f"{constellation} | Signal ID {signal_id}: "
        f"{count} observations"
    )

print(f"\nSaved to: {output_file}")