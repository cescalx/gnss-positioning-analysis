import csv
import math
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data"
FIGURES_DIR = PROJECT_DIR / "figures"
FIGURES_DIR.mkdir(exist_ok=True)

FILES = {
    "Outside": DATA_DIR / "raw_nmea_20261011_203635.csv",
    "Inside": DATA_DIR / "raw_nmea_20261011_205435.csv",
}

def nmea_to_degrees(value, hemisphere):
    coordinate = float(value)
    degrees = int(coordinate / 100)
    minutes = coordinate - degrees * 100

    result = degrees + minutes / 60

    if hemisphere in ("S", "W"):
        result = -result

    return result


def analyse_file(path):
    positions = []
    gps_signals = []

    with open(path, newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            sentence = row["nmea_sentence"]

            if not sentence.startswith("$"):
                continue

            fields = sentence.split("*")[0].split(",")
            message_type = fields[0]

            if message_type.endswith("GGA"):
                try:
                    quality = int(fields[6])

                    if quality == 0:
                        continue

                    positions.append({
                        "latitude": nmea_to_degrees(
                            fields[2], fields[3]
                        ),
                        "longitude": nmea_to_degrees(
                            fields[4], fields[5]
                        ),
                        "satellites": int(fields[7]),
                        "hdop": float(fields[8]),
                    })
                except (ValueError, IndexError):
                    continue

            elif message_type == "$GPGSV":
                try:
                    signal_id = fields[-1]

                    if signal_id not in ("1", "8"):
                        continue

                    satellite_fields = fields[4:-1]

                    for i in range(0, len(satellite_fields) - 3, 4):
                        cn0 = float(satellite_fields[i + 3])

                        if cn0 > 0:
                            gps_signals.append({
                                "signal": (
                                    "L1" if signal_id == "1"
                                    else "L5"
                                ),
                                "cn0_dbhz": cn0,
                            })

                except (ValueError, IndexError):
                    continue

    df = pd.DataFrame(positions)
    signals = pd.DataFrame(gps_signals)

    if df.empty:
        raise ValueError(f"No valid positions in {path.name}")

    mean_lat = df["latitude"].mean()
    mean_lon = df["longitude"].mean()

    df["north_m"] = (
        df["latitude"] - mean_lat
    ) * 111320

    df["east_m"] = (
        df["longitude"] - mean_lon
    ) * 111320 * math.cos(math.radians(mean_lat))

    df["scatter_m"] = (
        df["north_m"] ** 2 + df["east_m"] ** 2
    ) ** 0.5

    summary = {
        "Fixes": len(df),
        "Mean satellites": df["satellites"].mean(),
        "Mean HDOP": df["hdop"].mean(),
        "95th percentile scatter (m)": (
            df["scatter_m"].quantile(0.95)
        ),
    }

    for signal in ("L1", "L5"):
        subset = signals[signals["signal"] == signal]

        summary[f"Mean GPS {signal} C/N0"] = (
            subset["cn0_dbhz"].mean()
            if not subset.empty else float("nan")
        )

    return summary


results = {
    name: analyse_file(path)
    for name, path in FILES.items()
}

comparison = pd.DataFrame(results).T

print("\nOUTSIDE VS INSIDE GNSS COMPARISON")
print("--------------------------------")
print(comparison.round(2).to_string())

comparison.to_csv(DATA_DIR / "environment_comparison.csv")

# Plot selected comparison metrics
metrics = [
    "Mean satellites",
    "Mean HDOP",
    "95th percentile scatter (m)",
    "Mean GPS L1 C/N0",
    "Mean GPS L5 C/N0",
]

for metric in metrics:
    plt.figure(figsize=(7, 5))

    comparison[metric].plot(kind="bar")

    plt.title(metric)
    plt.ylabel(metric)
    plt.xticks(rotation=0)
    plt.grid(axis="y", alpha=0.3)
    plt.tight_layout()

    filename = (
        metric.lower()
        .replace(" ", "_")
        .replace("/", "_")
        .replace("(", "")
        .replace(")", "")
    )

    plt.savefig(
        FIGURES_DIR / f"environment_{filename}.png",
        dpi=300
    )

    plt.close()

print("\nComparison graphs saved to figures/")
print("Summary saved to data/environment_comparison.csv")
