from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt

# Project folders
PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data"
FIGURES_DIR = PROJECT_DIR / "figures"
FIGURES_DIR.mkdir(exist_ok=True)

# Load your real receiver measurements
df = pd.read_csv(DATA_DIR / "satellite_signals.csv")

# Convert timestamps
df["timestamp_utc"] = pd.to_datetime(
    df["timestamp_utc"], utc=True
)

# Select GPS measurements
gps = df[df["constellation"] == "GPS"].copy()

gps["signal_id"] = pd.to_numeric(
    gps["signal_id"], errors="coerce"
)

# GPS signal IDs from Quectel documentation
signal_names = {
    1: "L1",
    8: "L5",
}

gps = gps[gps["signal_id"].isin(signal_names)]

gps["signal"] = gps["signal_id"].map(signal_names)

# Keep valid C/N0 measurements
gps = gps.dropna(subset=["cn0_dbhz", "elevation_deg"])

gps = gps[
    (gps["cn0_dbhz"] > 0)
    & (gps["elevation_deg"].between(0, 90))
]

# Summary statistics
print("\nGPS DUAL-FREQUENCY SIGNAL ANALYSIS")
print("-----------------------------------")

print(
    gps.groupby("signal")["cn0_dbhz"]
    .agg(["count", "mean", "std"])
    .round(2)
)

# --------------------------------------------------
# Plot 1: C/N0 versus elevation for each signal
# --------------------------------------------------

plt.figure(figsize=(10, 6))

for signal, group in gps.groupby("signal"):
    plt.scatter(
        group["elevation_deg"],
        group["cn0_dbhz"],
        label=signal,
        alpha=0.4,
        s=15,
    )

plt.xlabel("Satellite elevation (degrees)")
plt.ylabel("C/N₀ (dB-Hz)")
plt.title("GPS L1 vs L5 Signal Quality")
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(
    FIGURES_DIR / "gps_l1_vs_l5.png",
    dpi=300
)

plt.show()

# --------------------------------------------------
# Plot 2: Compare the same satellite over time
# --------------------------------------------------

# Round timestamps to the nearest second
gps["epoch"] = gps["timestamp_utc"].dt.round("s")

# Keep one observation per satellite, epoch and signal
paired = gps.pivot_table(
    index=["epoch", "satellite_id"],
    columns="signal",
    values="cn0_dbhz",
    aggfunc="mean",
).dropna(subset=["L1", "L5"])

print("\nMATCHED GPS L1/L5 OBSERVATIONS")
print("-----------------------------------")
print(f"Matched satellite-epochs: {len(paired)}")

if not paired.empty:
    paired["L5_minus_L1"] = paired["L5"] - paired["L1"]

    print(
        f"Mean L5 - L1 C/N0: "
        f"{paired['L5_minus_L1'].mean():.2f} dB-Hz"
    )

    plt.figure(figsize=(9, 6))

    plt.scatter(
        paired["L1"],
        paired["L5"],
        alpha=0.4,
        s=18,
    )

    lower = min(paired["L1"].min(), paired["L5"].min())
    upper = max(paired["L1"].max(), paired["L5"].max())

    plt.plot(
        [lower, upper],
        [lower, upper],
        linestyle="--",
        color="black",
        label="Equal C/N₀",
    )

    plt.xlabel("GPS L1 C/N₀ (dB-Hz)")
    plt.ylabel("GPS L5 C/N₀ (dB-Hz)")
    plt.title("Matched GPS L1 and L5 Signal Quality")
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()

    plt.savefig(
        FIGURES_DIR / "gps_matched_l1_l5.png",
        dpi=300
    )

    plt.show()

else:
    print("No matched L1/L5 observations found.")