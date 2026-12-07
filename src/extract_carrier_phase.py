from pathlib import Path
from pyrtcm import RTCMReader

PROJECT_DIR = Path(__file__).resolve().parent.parent
INPUT_FILE = PROJECT_DIR / "data" / "rtcm_test_2.bin"

C = 299792458.0

FREQUENCIES = {
    "1C": 1575.42e6,  # GPS L1
    "5Q": 1176.45e6,  # GPS L5
}

TARGET_SATELLITE = 18

with open(INPUT_FILE, "rb") as stream:

    reader = RTCMReader(stream, quitonerror=0)

    for _, message in reader:

        if message is None or message.identity != "1077":
            continue

        # Identify satellites in the MSM message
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

        print("\nGPS 18 CARRIER-PHASE MEASUREMENTS")
        print("----------------------------------")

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

            fine_phase = getattr(
                message, f"DF406_{suffix}", None
            )

            rough_range = rough_ranges.get(
                TARGET_SATELLITE
            )

            if (
                signal not in FREQUENCIES
                or fine_phase is None
                or rough_range is None
            ):
                continue

            # Reconstruct carrier-phase range in metres
            phase_range_m = (
                rough_range + fine_phase
            ) * 1e-3 * C

            # Carrier wavelength
            wavelength = C / FREQUENCIES[signal]

            # Convert phase range into cycles
            phase_cycles = phase_range_m / wavelength

            print(f"\nGPS {satellite} — Signal {signal}")
            print(
                f"Carrier wavelength: {wavelength:.6f} m"
            )
            print(
                f"Carrier-phase range: {phase_range_m:,.4f} m"
            )
            print(
                f"Carrier-phase observable: {phase_cycles:,.3f} cycles"
            )

        break

print("\nExtraction complete.")
