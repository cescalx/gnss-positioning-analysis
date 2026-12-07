import serial
import time
from pathlib import Path
from datetime import datetime, timezone

# Receiver settings
PORT = "/dev/cu.usbserial-10"
BAUD = 115200
DURATION = 30  # seconds

# Project folders
PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
output_file = DATA_DIR / f"raw_binary_{timestamp}.bin"

def pair_command(body):
    checksum = 0
    for character in body:
        checksum ^= ord(character)
    return f"${body}*{checksum:02X}\r\n".encode("ascii")

print("\nGNSS BINARY MEASUREMENT TEST")
print("--------------------------------")
print(f"Recording duration: {DURATION} seconds")
print(f"Output file: {output_file.name}")

with serial.Serial(PORT, BAUD, timeout=0.5) as receiver:

    try:
        print("\nEnabling raw measurement output...")
        receiver.write(pair_command("PAIR830,1"))
        receiver.flush()

        start = time.monotonic()
        total_bytes = 0

        with open(output_file, "wb") as file:

            while time.monotonic() - start < DURATION:
                data = receiver.read(4096)

                if data:
                    file.write(data)
                    total_bytes += len(data)

        print(f"\nRecorded {total_bytes:,} bytes")

    finally:
        print("\nRestoring original receiver setting...")
        receiver.write(pair_command("PAIR830,0"))
        receiver.flush()
        time.sleep(1)

print("\nRecording complete!")
print(f"Saved to: {output_file}")