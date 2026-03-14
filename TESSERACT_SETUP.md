# Tesseract OCR Setup Guide

This Receipt Data Extractor now uses **Tesseract OCR** for fast, local text extraction from receipt images. No API keys required!

## Installation Instructions

### Windows

1. **Download Tesseract Installer**
   - Visit: https://github.com/UB-Mannheim/tesseract/wiki
   - Download the latest installer (e.g., `tesseract-ocr-w64-setup-v5.x.x.exe`)

2. **Run the Installer**
   - Execute the installer and follow the prompts
   - Default installation path: `C:\Program Files\Tesseract-OCR`
   - Note this path - you may need it later

3. **Verify Installation**
   ```powershell
   tesseract --version
   ```
   If you see the version number, Tesseract is correctly installed.

4. **Configure Python Path (if needed)**
   If the app cannot find Tesseract, add this line at the top of `streamlit_app.py`:
   ```python
   import pytesseract
   pytesseract.pytesseract.pytesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
   ```

### macOS

```bash
brew install tesseract
```

Verify installation:
```bash
tesseract --version
```

### Linux (Ubuntu/Debian)

```bash
sudo apt-get update
sudo apt-get install tesseract-ocr
```

Verify installation:
```bash
tesseract --version
```

---

## Python Dependencies

The required Python packages are listed in `requirements.txt`:

```
streamlit>=1.28.0
pandas>=2.0.0
pillow>=9.0.0
pytesseract>=0.3.13
```

Install them with:
```bash
pip install -r requirements.txt
```

---

## Running the Application

```bash
cd "c:\Users\rohit\OneDrive\Desktop\Image Proc"
streamlit run streamlit_app.py
```

The app will launch at `http://localhost:8501`

---

## Features

✓ **Manual Entry** - Manually enter receipt details  
✓ **Image Upload** - Upload receipt images (JPG, PNG)  
✓ **Camera Capture** - Capture photos using device camera  
✓ **JSON Import** - Load pre-extracted data from JSON files  
✓ **Trip Management** - Group multiple fuel fillings into trips  
✓ **Export** - Download records as JSON or CSV  
✓ **Text Extraction** - Automatic OCR via Tesseract (no API key needed)

---

## Fuel Types Supported

- **Petrol** (Liters)
- **Diesel** (Liters) 
- **CNG** (Kilograms)
- **Electric** (Kilowatt-hours)
- **LPG** (Kilograms)

---

## Troubleshooting

**Issue**: "Tesseract is not installed or it's not in your PATH"

**Solution**: 
1. Verify Tesseract is installed: `tesseract --version`
2. If not found, check your installation path
3. Add the path to your system environment variables or configure it in the app as shown above

**Issue**: Poor OCR results

**Solution**:
- Use clear, well-lit images
- Ensure text is horizontal (not rotated)
- Use high-resolution photos
- Try placing the receipt against a contrasting background

**Issue**: Slow text extraction

**This is normal** - Tesseract needs a moment to process each image. Processing time depends on:
- Image resolution
- Image quality
- System hardware

---

## Privacy & Security

✓ **No cloud upload** - All processing happens locally  
✓ **No API keys** - No credentials stored or transmitted  
✓ **Data stays on your computer** - Complete privacy for sensitive financial data  

---

## Version Info

- **App Version**: 3.0 (Tesseract Edition)
- **Python**: 3.10+
- **Tesseract**: 4.0+ recommended
