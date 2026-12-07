from pathlib import Path
from pyrtcm import RTCMReader

PROJECT_DIR = Path(__file__).resolve().parent.parent
INPUT_FILE = PROJECT_DIR / "data" / "rtcm_test_2.bin"

C = 299792458.0

FREQUENCIES = {
    "1C": 1575.42e6,  # GPS L1 C/A
    "5Q": 1176.45e6,  # GPS L5 Q
}

with open(INPUT_FILE, "rb") as stream:
    reader = RTCMReader(stream, quitonerror=0)

    for _, message in reader:
        if message is None or message.identity != "1077":
            continue

        # Satellite ordering in the MSM7 satellite mask
        satellites = sorted({
            int(getattr(message, field))
            for field in vars(message)
            if field.startswith("CELLPRN_")
        })

        # Match each satellite to its rough phase-range rate
        rough_rates = {}

        for index, satellite in enumerate(satellites, start=1):
            suffix = f"{index:02d}"
            rough_rates[satellite] = getattr(
                message, f"DF399_{suffix}", None
            )

        print("\nGPS 18 DOPPLER MEASUREMENTS")
        print("---------------------------")

        for i in range(1, 100):
            suffix = f"{i:02d}"

            satellite = getattr(message, f"CELLPRN_{suffix}", None)
            signal = getattr(message, f"CELLSIG_{suffix}", None)
            fine_rate = getattr(message, f"DF404_{suffix}", None)

            if satellite is None:
                break

            if int(satellite) != 18:
                continue

            if signal not in FREQUENCIES:
                continue

            rough_rate = rough_rates.get(18)

            if rough_rate is None or fine_rate is None:
                continue

            total_rate = rough_rate + fine_rate
            wavelength = C / FREQUENCIES[signal]
            doppler = -total_rate / wavelength

            print(f"\nGPS 18 — Signal {signal}")
            print(f"Rough rate: {rough_rate:.4f} m/s")
            print(f"Fine rate: {fine_rate:.4f} m/s")
            print(f"Total phase-range rate: {total_rate:.4f} m/s")
            print(f"Doppler shift: {doppler:.2f} Hz")

        break
    