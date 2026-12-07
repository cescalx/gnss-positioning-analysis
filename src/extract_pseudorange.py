from pathlib import Path
from pyrtcm import RTCMReader

PROJECT_DIR = Path(__file__).resolve().parent.parent
INPUT_FILE = PROJECT_DIR / "data" / "rtcm_test_2.bin"

C = 299792458.0

with open(INPUT_FILE, "rb") as stream:
    reader = RTCMReader(stream, quitonerror=0)

    for _, message in reader:

        if message is None or message.identity != "1077":
            continue

        # Satellite ordering in the MSM satellite mask
        satellites = sorted({
            int(getattr(message, field))
            for field in vars(message)
            if field.startswith("CELLPRN_")
        })

        rough_ranges = {}

        for index, satellite in enumerate(satellites, start=1):
            suffix = f"{index:02d}"

            integer_ms = getattr(message, f"DF397_{suffix}", None)
            fractional_ms = getattr(message, f"DF398_{suffix}", None)

            if integer_ms is None or fractional_ms is None:
                continue

            rough_ranges[satellite] = integer_ms + fractional_ms

        print("\nGPS PSEUDORANGE MEASUREMENTS")
        print("--------------------------------")

        for i in range(1, 100):

            suffix = f"{i:02d}"

            satellite = getattr(
                message, f"CELLPRN_{suffix}", None
            )

            if satellite is None:
                break

            signal = getattr(
                message, f"CELLSIG_{suffix}", None
            )

            fine_range = getattr(
                message, f"DF405_{suffix}", None
            )

            rough_range = rough_ranges.get(int(satellite))

            if rough_range is None or fine_range is None:
                continue

            # Total signal travel time in milliseconds
            total_ms = rough_range + fine_range

            # Convert milliseconds to metres
            pseudorange = total_ms * 1e-3 * C

            print(
                f"GPS {satellite} | "
                f"Signal {signal} | "
                f"Pseudorange: {pseudorange:,.3f} m"
            )

        break

print("\nExtraction complete.")