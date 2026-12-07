import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Project folders
PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data"
FIGURES_DIR = PROJECT_DIR / "figures"

FIGURES_DIR.mkdir(exist_ok=True)

# Load measurements
df = pd.read_csv(DATA_DIR / "satellite_signals.csv")

# Remove invalid measurements
df = df.dropna(subset=["elevation_deg", "cn0_dbhz"])

df = df[
    (df["elevation_deg"] >= 0) &
    (df["elevation_deg"] <= 90) &
    (df["cn0_dbhz"] > 0)
]

print("\nSATELLITE SIGNAL QUALITY ANALYSIS")
print("--------------------------------")
print(f"Valid observations: {len(df)}")
print(f"Mean C/N0: {df['cn0_dbhz'].mean():.2f} dB-Hz")

# Plot C/N0 against satellite elevation
plt.figure(figsize=(10, 6))

for constellation, group in df.groupby("constellation"):
    plt.scatter(
        group["elevation_deg"],
        group["cn0_dbhz"],
        s=12,
        alpha=0.35,
        label=constellation
    )

plt.xlabel("Satellite elevation (degrees)")
plt.ylabel("C/N₀ (dB-Hz)")
plt.title("GNSS Signal Quality vs Satellite Elevation")

plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()

# Save plot
output = FIGURES_DIR / "cn0_vs_elevation.png"
plt.savefig(output, dpi=300)

plt.show()

print(f"\nPlot saved to: {output}")
