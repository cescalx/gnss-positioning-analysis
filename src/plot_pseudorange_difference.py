from pathlib import Path
from pyrtcm import RTCMReader
import pandas as pd
import matplotlib.pyplot as plt

PROJECT_DIR = Path(__file__).resolve().parent.parent
INPUT_FILE = PROJECT_DIR / "data" / "rtcm_test_2.bin"
FIGURES_DIR = PROJECT_DIR / "figures"

FIGURES_DIR.mkdir(exist_ok=True)

C = 299792458.0
TARGET_SATELLITE = 18

observations = []

with open(INPUT_FILE, "rb") as stream:
    reader = RTCMReader(stream, quitonerror=0)

    for _, message in reader:

        if message is None or message.identity != "1077":
            continue

        epoch_ms = getattr(message, "DF004", None)

        if epoch_ms is None:
            continue

        # Identify satellite ordering
        satellites = sorted({
            int(value)
            for field, value in vars(message).items()
            if field.startswith("CELLPRN_")
        })

        rough_ranges = {}

        for index, satellite in enumerate(satellites, start=1):
            suffix = f"{index:02d}"

            integer_ms = getattr(
                message, f"DF397_{suffix}", None
            )

            fractional_ms = getattr(
                message, f"DF398_{suffix}", None
            )

            if integer_ms is None or fractional_ms is None:
                continue

            rough_ranges[satellite] = (
                integer_ms + fractional_ms
            )

        # Extract L1 and L5 pseudoranges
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

            fine_range = getattr(
                message, f"DF405_{suffix}", None
            )

            rough_range = rough_ranges.get(
                TARGET_SATELLITE
            )

            if (
                signal not in ("1C", "5Q")
                or fine_range is None
                or rough_range is None
            ):
                continue

            pseudorange = (
                rough_range + fine_range
            ) * 1e-3 * C

            observations.append({
                "epoch_ms": epoch_ms,
                "signal": signal,
                "pseudorange_m": pseudorange
            })

df = pd.DataFrame(observations)

if df.empty:
    raise RuntimeError("No GPS 18 observations found.")

# Put L1 and L5 side by side for each epoch
paired = df.pivot_table(
    index="epoch_ms",
    columns="signal",
    values="pseudorange_m",
    aggfunc="mean"
)

paired = paired.dropna(subset=["1C", "5Q"])

if paired.empty:
    raise RuntimeError(
        "No epochs contain both L1 and L5 measurements."
    )

paired["difference_m"] = paired["5Q"] - paired["1C"]

paired["time_s"] = (
    paired.index - paired.index.min()
) / 1000

# Save results
CSV_OUTPUT = PROJECT_DIR / "data" / "gps18_pseudorange_difference.csv"

paired.to_csv(CSV_OUTPUT)

print("\nGPS 18 L1/L5 PSEUDORANGE ANALYSIS")
print("------------------------------------")
print("Paired observations:", len(paired))

print("\nPseudorange difference statistics:")
print(paired["difference_m"].describe().round(4))

# Plot
plt.figure(figsize=(11, 6))

plt.plot(
    paired["time_s"],
    paired["difference_m"],
    marker="o",
    linewidth=1.5,
    markersize=4,
    color="#17365D"
)

plt.axhline(
    paired["difference_m"].mean(),
    linestyle="--",
    color="#C55A11",
    label="Mean difference"
)

plt.title("GPS 18 — L5 minus L1 Pseudorange")
plt.xlabel("Time since first observation (s)")
plt.ylabel("Pseudorange difference (m)")
plt.grid(alpha=0.3)
plt.legend()
plt.tight_layout()

FIGURE_OUTPUT = FIGURES_DIR / "gps18_pseudorange_difference.png"

plt.savefig(FIGURE_OUTPUT, dpi=300)
plt.show()

print("\nCSV saved to:", CSV_OUTPUT)
print("Graph saved to:", FIGURE_OUTPUT)

