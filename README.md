# 🖼 EXIF Metadata Extractor

A command-line Python tool that reads the **hidden metadata** embedded inside image files — and warns you if GPS coordinates are found.

---

## 📌 What It Does

- Extracts **EXIF metadata** from JPEG and TIFF images
- Shows: camera make/model, date taken, exposure settings, GPS location
- **Privacy warning**: alerts you if the image contains GPS coordinates
- Generates a **Google Maps link** for any GPS data found
- Shows basic file info (dimensions, format, colour mode) for any image

---

## 🧠 How It Works (for beginners)

### What is EXIF?
**EXIF** stands for *Exchangeable Image File Format*.  
When you take a photo on a phone or camera, the device secretly writes extra information into the image file alongside the pixels:

| Data stored | Example |
|---|---|
| Camera/phone model | `Apple iPhone 14 Pro` |
| Date & time | `2023:08:15 14:32:07` |
| GPS coordinates | `51.5074°N, 0.1278°W` |
| Aperture / shutter speed | `f/1.8`, `1/1000s` |
| ISO speed | `50` |
| Software used | `Lightroom 6.0` |

This data is **invisible** when you look at the photo, but anyone who receives the file can extract it.

### Why GPS in Photos is a Privacy Risk
Photos posted on social media **often retain GPS data**.  
This means strangers can extract the exact location of your home, workplace, or daily routine from photos you post online.

### How the Code Works
1. Opens the image using **Pillow** (`PIL.Image.open`)
2. Calls `_getexif()` — returns raw EXIF as `{ numeric_id: value }`
3. Converts numeric IDs → readable names using `PIL.ExifTags.TAGS`
4. Decodes GPS from **DMS fractions** to **decimal degrees**:
   ```
   decimal = degrees + (minutes / 60) + (seconds / 3600)
   ```

---

## ⚙️ Setup

```bash
git clone https://github.com/YOUR_USERNAME/exif-metadata-extractor.git
cd exif-metadata-extractor

pip install -r requirements.txt   # installs Pillow

python metadata_extractor.py
```

Requires Python 3.8+

---

## 💻 Example Output

```
╔══════════════════════════════════════════════════════════╗
║         METADATA EXTRACTOR (EXIF)                       ║
╚══════════════════════════════════════════════════════════╝

  Enter image file path: /home/user/photos/holiday.jpg

════════════════════════════════════════════════════════════
  METADATA REPORT
════════════════════════════════════════════════════════════

  📁 FILE INFO
  ───────────────────────────────────────────────────────────
  Filename               holiday.jpg
  File size              3.2 MB
  Format                 JPEG
  Dimensions             4032 × 3024 px
  Colour mode            RGB

  📷 CAMERA / DEVICE
  ───────────────────────────────────────────────────────────
  Make                   Apple
  Model                  iPhone 14 Pro
  Software               16.5.1

  🕐 DATE & TIME
  ───────────────────────────────────────────────────────────
  DateTimeOriginal       2023:08:15 14:32:07

  ⚙  EXPOSURE SETTINGS
  ───────────────────────────────────────────────────────────
  Exposure time          1/1000 s
  F-number (aperture)    f/1.8
  ISO speed              50
  Focal length           6.9 mm

  🚨 GPS LOCATION  ← PRIVACY WARNING
  ───────────────────────────────────────────────────────────
  ⚠  This image contains GPS coordinates!

  Latitude               51.5074°
  Longitude              -0.1278°
  Altitude               15.0 metres

  Google Maps link:
  https://www.google.com/maps?q=51.5074,-0.1278
```

---

## 📁 Files

```
exif-metadata-extractor/
├── metadata_extractor.py   ← main script
├── requirements.txt        ← Pillow dependency
└── README.md
```

---

## 📚 Concepts You'll Learn

- Binary file formats and how metadata is embedded
- **Pillow (PIL)** — Python's image processing library
- Numeric tag IDs vs human-readable names (`PIL.ExifTags.TAGS`)
- **DMS to decimal** coordinate conversion
- Privacy implications of image metadata

---

## 🔒 How to Remove EXIF from Your Own Photos

```python
from PIL import Image

img = Image.open("photo_with_exif.jpg")
data = img.getdata()

clean = Image.new(img.mode, img.size)
clean.putdata(data)
clean.save("photo_no_exif.jpg")
```

This strips all metadata and saves a clean copy.

---

## ⚠️ Disclaimer

For educational purposes only. Only analyse images you own or have permission to inspect.
