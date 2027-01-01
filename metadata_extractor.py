"""
============================================================
  Metadata Extractor (EXIF)

  What it does:
    - Reads an image file (JPEG, TIFF, etc.)
    - Extracts hidden EXIF metadata embedded inside it
    - Shows: camera model, GPS location, date taken,
      exposure settings, software used, and more
    - ⚠ Warns loudly if GPS coordinates are found
      (a serious privacy risk — photos you upload online
       can reveal exactly where you live or work)

  What is EXIF?
    Every photo taken on a phone or digital camera secretly
    stores extra data alongside the image pixels. This data
    is invisible when you look at the photo but can be
    extracted by anyone who receives the file.

  Run:
    python metadata_extractor.py

  Install dependency first:
    pip install Pillow
============================================================
"""

import os
import sys

try:
    from PIL import Image
    from PIL.ExifTags import TAGS, GPSTAGS
except ImportError:
    print("\n  ❌  Pillow is not installed.")
    print("     Run:  pip install Pillow\n")
    sys.exit(1)


def get_exif_data(image_path: str) -> dict:
    """
    Opens the image and reads all raw EXIF data.
    Returns { tag_name: value } or empty dict if no EXIF found.

    _getexif() returns raw data as { numeric_tag_id: value }.
    We convert the numeric IDs to readable names using TAGS dict.
    """
    try:
        image = Image.open(image_path)
    except FileNotFoundError:
        raise FileNotFoundError(f"File not found: '{image_path}'")
    except Exception as e:
        raise ValueError(f"Cannot open image: {e}")

    raw_exif = image._getexif()

    if raw_exif is None:
        return {}

    exif_data = {}
    for tag_id, value in raw_exif.items():
        tag_name = TAGS.get(tag_id, str(tag_id))
        exif_data[tag_name] = value

    return exif_data


def decode_gps(gps_info: dict) -> dict:
    """
    GPS data in EXIF is stored in DMS format (Degrees, Minutes, Seconds)
    as rational numbers (fractions). This converts them to decimal degrees
    — the standard format used by Google Maps.

    Example:
      Raw:  ((37, 1), (46, 1), (2988, 100)), ref='N'
      →  37 + 46/60 + 29.88/3600 = 37.7830°
    """
    decoded = {}
    for tag_id, value in gps_info.items():
        tag_name = GPSTAGS.get(tag_id, str(tag_id))
        decoded[tag_name] = value

    result = {}

    if "GPSLatitude" in decoded and "GPSLatitudeRef" in decoded:
        lat = decoded["GPSLatitude"]
        lat_ref = decoded["GPSLatitudeRef"]
        decimal = lat[0] + lat[1] / 60.0 + lat[2] / 3600.0
        if lat_ref == "S":
            decimal = -decimal
        result["Latitude"] = round(decimal, 6)

    if "GPSLongitude" in decoded and "GPSLongitudeRef" in decoded:
        lon = decoded["GPSLongitude"]
        lon_ref = decoded["GPSLongitudeRef"]
        decimal = lon[0] + lon[1] / 60.0 + lon[2] / 3600.0
        if lon_ref == "W":
            decimal = -decimal
        result["Longitude"] = round(decimal, 6)

    if "GPSAltitude" in decoded:
        result["Altitude"] = f"{round(decoded['GPSAltitude'], 1)} metres"

    return result


def extract_and_display(image_path: str):
    """
    Full pipeline: open image → extract EXIF → organise → print report.
    """
    print(f"\n{'=' * 60}")
    print(f"  METADATA REPORT")
    print(f"{'=' * 60}")

    # ── Basic file info ──
    if not os.path.isfile(image_path):
        print(f"  ❌ File not found: '{image_path}'\n")
        return

    file_size = os.path.getsize(image_path)
    size_str  = f"{file_size / 1024:.1f} KB" if file_size < 1_048_576 else f"{file_size / 1_048_576:.2f} MB"

    try:
        image = Image.open(image_path)
        width, height = image.size
        img_format = image.format or "Unknown"
        img_mode   = image.mode
    except Exception as e:
        print(f"  ❌ Cannot open image: {e}\n")
        return

    print(f"\n  📁 FILE INFO")
    print(f"  {'─' * 55}")
    print(f"  {'Filename':<22} {os.path.basename(image_path)}")
    print(f"  {'File size':<22} {size_str}")
    print(f"  {'Format':<22} {img_format}")
    print(f"  {'Dimensions':<22} {width} × {height} px")
    print(f"  {'Colour mode':<22} {img_mode}")

    # ── EXIF ──
    try:
        exif = get_exif_data(image_path)
    except (FileNotFoundError, ValueError) as e:
        print(f"\n  ❌ {e}\n")
        return

    if not exif:
        print(f"\n  ℹ  No EXIF metadata found.")
        print(f"     (PNG files usually do not contain EXIF data)\n")
        return

    # ── Camera / Device ──
    camera_fields = ["Make", "Model", "Software", "LensModel", "LensMake"]
    camera_data   = {k: exif[k] for k in camera_fields if k in exif}
    if camera_data:
        print(f"\n  📷 CAMERA / DEVICE")
        print(f"  {'─' * 55}")
        for k, v in camera_data.items():
            print(f"  {k:<22} {str(v).strip()}")

    # ── Date & Time ──
    date_fields = ["DateTime", "DateTimeOriginal", "DateTimeDigitized"]
    date_data   = {k: exif[k] for k in date_fields if k in exif}
    if date_data:
        print(f"\n  🕐 DATE & TIME")
        print(f"  {'─' * 55}")
        for k, v in date_data.items():
            print(f"  {k:<22} {v}")

    # ── Exposure settings ──
    exposure_map = {
        "ExposureTime":    "Exposure time",
        "FNumber":         "F-number (aperture)",
        "ISOSpeedRatings": "ISO speed",
        "FocalLength":     "Focal length",
        "Flash":           "Flash",
        "WhiteBalance":    "White balance",
        "ExposureMode":    "Exposure mode",
    }
    exp_data = {label: exif[tag] for tag, label in exposure_map.items() if tag in exif}
    if exp_data:
        print(f"\n  ⚙  EXPOSURE SETTINGS")
        print(f"  {'─' * 55}")
        for label, val in exp_data.items():
            if label == "Exposure time" and isinstance(val, tuple):
                val = f"1/{int(val[1]/val[0])} s"
            elif label == "F-number (aperture)" and isinstance(val, tuple):
                val = f"f/{val[0]/val[1]:.1f}"
            elif label == "Focal length" and isinstance(val, tuple):
                val = f"{val[0]/val[1]:.1f} mm"
            print(f"  {label:<22} {val}")

    # ── GPS ──
    if "GPSInfo" in exif:
        gps = decode_gps(exif["GPSInfo"])
        print(f"\n  🚨 GPS LOCATION  ← PRIVACY WARNING")
        print(f"  {'─' * 55}")
        print(f"  ⚠  This image contains GPS coordinates!")
        print(f"     Anyone who receives this file can see where it was taken.\n")
        if "Latitude" in gps and "Longitude" in gps:
            lat, lon = gps["Latitude"], gps["Longitude"]
            print(f"  {'Latitude':<22} {lat}°")
            print(f"  {'Longitude':<22} {lon}°")
            if "Altitude" in gps:
                print(f"  {'Altitude':<22} {gps['Altitude']}")
            print(f"\n  Google Maps link:")
            print(f"  https://www.google.com/maps?q={lat},{lon}")

    print(f"\n{'=' * 60}\n")


def main():
    print("\n╔══════════════════════════════════════════════════════════╗")
    print("║         METADATA EXTRACTOR (EXIF)                       ║")
    print("╚══════════════════════════════════════════════════════════╝")
    print("  Supported: JPEG, TIFF  (PNG files rarely have EXIF)")
    print("  Type 'quit' to exit\n")

    while True:
        path = input("  Enter image file path: ").strip().strip("'\"")

        if path.lower() == "quit":
            print("\n  Goodbye!\n")
            break

        if not path:
            print("  ⚠  Please enter a file path.\n")
            continue

        extract_and_display(path)


if __name__ == "__main__":
    main()
