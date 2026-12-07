import csv
from collections import Counter
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

FILES = {
    "Outside 1": "raw_nmea_20261011_185958.csv",
    "Inside 1": "raw_nmea_20261011_190752.csv",
    "Outside 2": "raw_nmea_20261011_191606.csv",
    "Inside 2": "raw_nmea_20261011_192155.csv",
}

for location, filename in FILES.items():
    counts = Counter()
    values = {"L1": [], "L5": []}

    with open(DATA_DIR / filename, newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            sentence = row["nmea_sentence"]

            if not sentence.startswith("$GPGSV,"):
                continue

            fields = sentence.split("*")[0].split(",")

            signal_id = fields[-1]
            counts[signal_id] += 1

            if signal_id not in ("1", "8"):
                continue

            signal = "L1" if signal_id == "1" else "L5"

            satellite_fields = fields[4:-1]

            for i in range(0, len(satellite_fields) - 3, 4):
                try:
                    cn0 = float(satellite_fields[i + 3])

                    if cn0 > 0:
                        values[signal].append(cn0)

                except ValueError:
                    continue

    print(f"\n{location}")
    print("-" * 35)
    print("GSV sentence counts by signal ID:", dict(counts))

    for signal in ("L1", "L5"):
        observations = values[signal]

        if observations:
            mean = sum(observations) / len(observations)

            print(
                f"{signal}: {len(observations)} observations, "
                f"mean C/N0 = {mean:.2f} dB-Hz"
            )
        else:
            print(f"{signal}: No valid observations")
            