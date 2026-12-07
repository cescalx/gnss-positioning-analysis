from pathlib import Path

# Find the latest binary GNSS recording
PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data"

files = sorted(DATA_DIR.glob("raw_binary_*.bin"))

if not files:
    raise FileNotFoundError("No binary GNSS recordings found.")

file = files[-1]
data = file.read_bytes()

# Possible binary message header
header = bytes.fromhex("0424a1")

# Find occurrences
positions = []

for i in range(len(data) - len(header) + 1):
    if data.startswith(header, i):
        positions.append(i)

# Count NMEA messages
nmea_prefixes = [
    b"$GN",
    b"$GP",
    b"$GA",
    b"$GL",
    b"$GB",
    b"$GQ",
]

nmea_count = sum(
    data.count(prefix) for prefix in nmea_prefixes
)

print("\nGNSS BINARY DATA INSPECTION")
print("--------------------------------")

print(f"File: {file.name}")
print(f"Total bytes: {len(data):,}")
print(f"Possible binary headers: {len(positions)}")
print(f"NMEA sentence starts: {nmea_count}")

print("\nFirst 20 possible header positions:")
print(positions[:20])

print("\nDistances between consecutive headers:")
distances = [
    positions[i + 1] - positions[i]
    for i in range(len(positions) - 1)
]

print(distances[:20])
