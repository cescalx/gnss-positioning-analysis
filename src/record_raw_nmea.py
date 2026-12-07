import serial
import csv
import time
from datetime import datetime, timezone
from pathlib import Path

# --------------------------------------------------
# GNSS RECEIVER SETTINGS
# --------------------------------------------------

PORT = "/dev/cu.usbserial-10"
BAUD_RATE = 115200

# Record data for 15 minutes
DURATION = 900

# --------------------------------------------------
# FILE SETUP
# --------------------------------------------------

# Find the main project folder
PROJECT_DIR = Path(__file__).resolve().parent.parent

# Save recordings inside the data folder
DATA_DIR = PROJECT_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

# Give each recording a unique filename
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

output_file = DATA_DIR / f"raw_nmea_{timestamp}.csv"

# --------------------------------------------------
# START RECORDING
# --------------------------------------------------

print("\nGNSS RECEIVER DATA LOGGER")
print("------------------------------")
print(f"Port: {PORT}")
print(f"Baud rate: {BAUD_RATE}")
print(f"Recording duration: {DURATION} seconds")
print(f"Saving to: {output_file}")
print()

message_counts = {}

try:
    with serial.Serial(PORT, BAUD_RATE, timeout=1) as receiver:

        start_time = time.monotonic()

        with open(output_file, "w", newline="") as file:

            writer = csv.writer(file)

            # CSV column headings
            writer.writerow([
                "timestamp_utc",
                "message_type",
                "nmea_sentence"
            ])

            while time.monotonic() - start_time < DURATION:

                # Read data from the GNSS receiver
                raw = receiver.readline()

                if not raw:
                    continue

                # Convert incoming bytes into text
                sentence = raw.decode(
                    "ascii",
                    errors="replace"
                ).strip()

                # Only save NMEA messages
                if not sentence.startswith("$"):
                    continue

                # Identify the NMEA message type
                message_type = sentence[1:6]

                # Record the current UTC timestamp
                timestamp_utc = datetime.now(
                    timezone.utc
                ).isoformat()

                # Save the measurement
                writer.writerow([
                    timestamp_utc,
                    message_type,
                    sentence
                ])

                # Count each message type
                message_counts[message_type] = (
                    message_counts.get(message_type, 0) + 1
                )

except serial.SerialException as error:
    print(f"\nReceiver connection error: {error}")

else:
    print("\nRECORDING COMPLETE")
    print("------------------------------")

    for message_type, count in sorted(message_counts.items()):
        print(f"{message_type}: {count}")

    print(f"\nData saved to: {output_file}")