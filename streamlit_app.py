import streamlit as st
import json
import pandas as pd
from datetime import datetime
from pathlib import Path
import os
import base64
import re
from PIL import Image
import io
import pytesseract
import traceback
import logging

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configure Tesseract path for Windows - try multiple common paths
tesseract_paths = [
    r'C:\Program Files\Tesseract-OCR\tesseract.exe',
    r'C:\Program Files (x86)\Tesseract-OCR\tesseract.exe',
    r'C:\Users\rohit\AppData\Local\Tesseract-OCR\tesseract.exe',
]

tesseract_found = False
for path in tesseract_paths:
    if os.path.exists(path):
        pytesseract.pytesseract.pytesseract_cmd = path
        logger.info(f"✓ Tesseract found at: {path}")
        tesseract_found = True
        break

if not tesseract_found:
    logger.warning("⚠ Tesseract not found in common paths. Please ensure it's installed.")

# Fuel Type Schemas
FUEL_TYPES = {
    "Petrol": {
        "display_name": "Petrol",
        "unit": "Liters",
        "unit_abbrev": "L",
        "fields": ["merchant_name", "total_amount", "tax_amount", "date", "address", "quantity", "price_per_unit", "vehicle_registration", "odometer_reading"]
    },
    "Diesel": {
        "display_name": "Diesel",
        "unit": "Liters",
        "unit_abbrev": "L",
        "fields": ["merchant_name", "total_amount", "tax_amount", "date", "address", "quantity", "price_per_unit", "vehicle_registration", "odometer_reading"]
    },
    "CNG": {
        "display_name": "CNG",
        "unit": "Kilograms",
        "unit_abbrev": "kg",
        "fields": ["merchant_name", "total_amount", "tax_amount", "date", "address", "quantity", "price_per_unit", "vehicle_registration", "odometer_reading"]
    },
    "Electric": {
        "display_name": "Electric",
        "unit": "Kilowatt-hours",
        "unit_abbrev": "kWh",
        "fields": ["merchant_name", "total_amount", "tax_amount", "date", "address", "quantity", "price_per_unit", "charging_station_id", "odometer_reading"]
    },
    "LPG": {
        "display_name": "LPG",
        "unit": "Kilograms",
        "unit_abbrev": "kg",
        "fields": ["merchant_name", "total_amount", "tax_amount", "date", "address", "quantity", "price_per_unit", "vehicle_registration", "odometer_reading"]
    }
}

def get_fuel_schema(fuel_type):
    """Get the default schema for a specific fuel type"""
    return {
        "fuel_type": fuel_type,
        "merchant_name": "",
        "total_amount": 0.0,
        "tax_amount": 0.0,
        "quantity": 0.0,
        "price_per_unit": 0.0,
        "date": datetime.now().strftime("%Y-%m-%d"),
        "address": "",
        "vehicle_registration": "",
        "odometer_reading": 0,
        "charging_station_id": ""
    }


st.set_page_config(
    page_title="Receipt Data Extractor",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
        .stTabs [data-baseweb="tab-list"] button {
            font-size: 16px;
            font-weight: 600;
        }
        .metric-card {
            background: linear-gradient(135deg, #1f77b4 0%, #ff7f0e 100%);
            padding: 20px;
            border-radius: 10px;
            color: white;
        }
        .success-box {
            background: #d4edda;
            border: 1px solid #c3e6cb;
            border-radius: 5px;
            padding: 15px;
            color: #155724;
        }
        .error-box {
            background: #f8d7da;
            border: 1px solid #f5c6cb;
            border-radius: 5px;
            padding: 15px;
            color: #721c24;
        }
    </style>
""", unsafe_allow_html=True)

# Initialize session state
if 'current_fuel_type' not in st.session_state:
    st.session_state.current_fuel_type = "Petrol"

if 'receipt_data' not in st.session_state:
    st.session_state.receipt_data = get_fuel_schema("Petrol")

if 'current_trip' not in st.session_state:
    st.session_state.current_trip = {
        "trip_id": datetime.now().strftime("%Y%m%d_%H%M%S"),
        "fuel_type": "Petrol",
        "vehicle_registration": "",
        "start_odometer": 0,
        "end_odometer": 0,
        "fillings": [],
        "start_date": datetime.now().strftime("%Y-%m-%d")
    }

if 'submitted_records' not in st.session_state:
    st.session_state.submitted_records = []

# Title and Description
st.title("Receipt Data Extractor")
st.markdown("""
    Professional receipt and invoice data extraction system for Indian businesses.
    Extract, manage, and export financial records from images and JSON files.
""")

# Sidebar
with st.sidebar:
    st.header("Navigation")
    
    st.write("Select Fuel Type:")
    selected_fuel = st.selectbox(
        "Fuel Type",
        list(FUEL_TYPES.keys()),
        key="fuel_selector",
        label_visibility="collapsed"
    )
    
    if selected_fuel != st.session_state.current_fuel_type:
        st.session_state.current_fuel_type = selected_fuel
        st.session_state.receipt_data = get_fuel_schema(selected_fuel)
        st.rerun()
    
    st.markdown("---")
    page = st.radio("Select", ["Extract & Edit", "View Records", "Settings"])

# OCR Functions
def extract_text_from_image(image_bytes):
    """
    Extract text from image using Tesseract OCR.
    
    Args:
        image_bytes: Image bytes from file upload or camera input
        
    Returns:
        str: Extracted text from image, or None if extraction failed
    """
    try:
        # Add Tesseract to PATH environment variable
        tesseract_dir = r'C:\Program Files\Tesseract-OCR'
        if tesseract_dir not in os.environ.get('PATH', ''):
            os.environ['PATH'] = f"{tesseract_dir};{os.environ.get('PATH', '')}"
            logger.info(f"✓ Added {tesseract_dir} to PATH")
        
        # Set pytesseract command for Windows
        pytesseract.pytesseract.pytesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
        
        # Convert bytes to PIL Image
        image = Image.open(io.BytesIO(image_bytes))
        logger.info(f"Image loaded: Size={image.size}, Mode={image.mode}")
        
        # Extract text using Tesseract
        extracted_text = pytesseract.image_to_string(image)
        logger.info(f"✓ Text extracted: {len(extracted_text)} characters")
        
        return extracted_text if extracted_text.strip() else None
        
    except Exception as e:
        logger.error(f"Error extracting text: {type(e).__name__}: {e}")
        logger.error(traceback.format_exc())
        return None

def parse_receipt_text(text):
    """
    Parse OCR extracted text to extract structured receipt data.
    
    Args:
        text: Raw text extracted from receipt image
        
    Returns:
        dict: Parsed receipt data with key fields
    """
    parsed = {
        "merchant_name": "",
        "total_amount": 0.0,
        "tax_amount": 0.0,
        "quantity": 0.0,
        "price_per_unit": 0.0,
        "address": "",
        "date": datetime.now().strftime("%Y-%m-%d"),
        "vehicle_registration": "",
        "odometer_reading": 0
    }
    
    try:
        # Extract merchant/station name (look for common patterns)
        merchant_patterns = [
            r'(?:pump|station|petrol|diesel|fuel|ioga|lega|Shell|BP|Jio|Essar)\s+[A-Za-z\s]+(?=\n|$)',
            r'^[A-Za-z\s]+(?:Express|Way|Road|Lane|Street)',
            r'Standard\s+[A-Za-z\s]+'
        ]
        
        for pattern in merchant_patterns:
            match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)
            if match:
                parsed["merchant_name"] = match.group(0).strip()[:50]
                break
        
        # If no merchant found, try to get first meaningful line
        if not parsed["merchant_name"]:
            lines = [l.strip() for l in text.split('\n') if l.strip() and len(l.strip()) > 3]
            if lines:
                parsed["merchant_name"] = lines[0][:50]
        
        # Helper function to parse currency amounts (handles both 3,500.00 and 3500.00 formats)
        def parse_amount(amount_str):
            # Remove currency symbols
            amount_str = amount_str.replace('₹', '').replace('INR', '').strip()
            # Remove spaces
            amount_str = amount_str.replace(' ', '')
            # Handle Indian format: 3,500.00 -> remove comma
            if ',' in amount_str and '.' in amount_str:
                amount_str = amount_str.replace(',', '')  # 3,500.00 -> 3500.00
            elif ',' in amount_str:
                # Could be 3,50 (comma as decimal) or 3,500 (comma as thousands)
                if amount_str.count(',') > 1:
                    amount_str = amount_str.replace(',', '')  # Multiple commas, remove all
                else:
                    # Single comma - if 2 digits after comma, it's decimal format
                    parts = amount_str.split(',')
                    if len(parts[1]) == 2:
                        amount_str = amount_str.replace(',', '.')  # 3,50 -> 3.50
                    else:
                        amount_str = amount_str.replace(',', '')  # 3,500 -> 3500
            return float(amount_str)
        
        # Extract total amount (look for "Total" or "Total Paid" patterns)
        total_patterns = [
            r'Total\s+(?:Paid|Amount)?[\s:]*₹?\s*([\d,\.]+)',
            r'(?:Total|Amount)\s*(?:Paid)?[\s:]*(?:INR|₹)?\s*([\d,\.]+)',
        ]
        
        for pattern in total_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                try:
                    parsed["total_amount"] = parse_amount(match.group(1))
                    break
                except:
                    continue
        
        # Extract tax amount (look for GST/TAX patterns)
        tax_patterns = [
            r'GST\s+\d+%?\s*:?\s*₹?\s*([\d,\.]+)',
            r'CGST\s*\d+%?\s*:?\s*₹?\s*([\d,\.]+)',
            r'TAX\s*:?\s*₹?\s*([\d,\.]+)',
        ]
        
        for pattern in tax_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                try:
                    parsed["tax_amount"] = parse_amount(match.group(1))
                    break
                except:
                    continue
        
        # Extract quantity (look for liters/quantity patterns)
        quantity_patterns = [
            r'([\d,\.]+)\s*(?:L|Ltr|Liter|liters|qty)',
            r'(?:Quantity|Qty|Volume)\s*[:=\s]*([\d,\.]+)\s*(?:L|Liter)?'
        ]
        
        for pattern in quantity_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                try:
                    parsed["quantity"] = parse_amount(match.group(1))
                    break
                except:
                    continue
        
        # Extract address (look for location/place patterns)
        address_patterns = [
            r'(?:Standard|Expressway|Highway|Road|Lane|Street|Plaza)\s+[A-Za-z\s]+(?=\n|,)',
            r'(?:Place|Location|Address|Area)\s*[:=\s]([A-Za-z\s]+)'
        ]
        
        for pattern in address_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                parsed["address"] = match.group(0).strip()[:100]
                break
        
        # Extract vehicle registration if present
        vehicle_patterns = [
            r'([A-Z]{2}\d{2}[A-Z]{2}\d{4})',  # Indian vehicle format
            r'(?:Vehicle|Reg|Registration)\s*[:=\s]*([A-Z0-9\-]+)'
        ]
        
        for pattern in vehicle_patterns:
            match = re.search(pattern, text)
            if match:
                parsed["vehicle_registration"] = match.group(1).strip()
                break
        
        # Calculate price per unit if we have total and quantity
        if parsed["quantity"] > 0 and parsed["total_amount"] > 0:
            parsed["price_per_unit"] = parsed["total_amount"] / parsed["quantity"]
        
        logger.info(f"✓ Parsed receipt data: {parsed}")
        return parsed
        
    except Exception as e:
        logger.error(f"Error parsing receipt text: {type(e).__name__}: {e}")
        return parsed

if page == "Extract & Edit":
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("Input Source")
        input_type = st.radio("Select input type:", ["Manual Entry", "Upload Image", "Capture Photo", "Upload JSON"])
        
        if input_type == "Manual Entry":
            st.markdown("---")
            st.write(f"Enter {FUEL_TYPES[st.session_state.current_fuel_type]['display_name']} receipt details:")
            
            col_a, col_b = st.columns(2)
            with col_a:
                merchant_name = st.text_input(
                    "Petrol Pump/Station Name",
                    value=st.session_state.receipt_data.get("merchant_name", ""),
                    key="merchant_input",
                    help="Business name"
                )
                total_amount = st.number_input(
                    "Total Amount (INR)",
                    min_value=0.0,
                    step=0.01,
                    value=st.session_state.receipt_data.get("total_amount", 0.0),
                    key="total_input"
                )
                quantity = st.number_input(
                    f"Quantity ({FUEL_TYPES[st.session_state.current_fuel_type]['unit_abbrev']})",
                    min_value=0.0,
                    step=0.01,
                    value=st.session_state.receipt_data.get("quantity", 0.0),
                    key="quantity_input"
                )
            
            with col_b:
                tax_amount = st.number_input(
                    "Tax Amount (INR)",
                    min_value=0.0,
                    step=0.01,
                    value=st.session_state.receipt_data.get("tax_amount", 0.0),
                    key="tax_input"
                )
                receipt_date = st.date_input(
                    "Date",
                    value=datetime.strptime(st.session_state.receipt_data.get("date", "2026-03-13"), "%Y-%m-%d"),
                    key="date_input"
                )
                price_per_unit = st.number_input(
                    f"Price per {FUEL_TYPES[st.session_state.current_fuel_type]['unit_abbrev']} (INR)",
                    min_value=0.0,
                    step=0.01,
                    value=st.session_state.receipt_data.get("price_per_unit", 0.0),
                    key="price_input"
                )
            
            address = st.text_area(
                "Address",
                value=st.session_state.receipt_data.get("address", ""),
                height=80,
                key="address_input",
                help="Petrol pump address"
            )
            
            # Fuel-specific fields
            col_f1, col_f2 = st.columns(2)
            with col_f1:
                vehicle_reg = st.text_input(
                    "Vehicle Registration Number",
                    value=st.session_state.receipt_data.get("vehicle_registration", ""),
                    key="vehicle_input",
                    help="Optional: Vehicle number plate"
                )
            
            with col_f2:
                odometer = st.number_input(
                    "Odometer Reading (km)",
                    min_value=0,
                    step=1,
                    value=st.session_state.receipt_data.get("odometer_reading", 0),
                    key="odometer_input",
                    help="Optional: Current odometer reading"
                )
            
            # Update session state
            st.session_state.receipt_data = {
                "fuel_type": st.session_state.current_fuel_type,
                "merchant_name": merchant_name,
                "total_amount": float(total_amount),
                "tax_amount": float(tax_amount),
                "quantity": float(quantity),
                "price_per_unit": float(price_per_unit),
                "date": receipt_date.strftime("%Y-%m-%d"),
                "address": address,
                "vehicle_registration": vehicle_reg,
                "odometer_reading": int(odometer),
                "charging_station_id": ""
            }
        
        elif input_type == "Upload Image":
            st.markdown("---")
            st.write("Upload receipt image (JPG, PNG):")
            uploaded_image = st.file_uploader("Choose an image", type=["jpg", "jpeg", "png"])
            
            if uploaded_image is not None:
                st.image(uploaded_image, caption="Uploaded Receipt", use_column_width=True)
                
                image_bytes = uploaded_image.read()
                
                with st.spinner("🔍 Extracting text from receipt..."):
                    extracted_text = extract_text_from_image(image_bytes)
                
                if extracted_text:
                    st.success("✓ Text extracted successfully!")
                    st.write("**Extracted Text:**")
                    st.text(extracted_text)
                    
                    # Parse extracted text and populate form
                    parsed_data = parse_receipt_text(extracted_text)
                    
                    # Update receipt_data with parsed values
                    st.session_state.receipt_data = {
                        "fuel_type": st.session_state.current_fuel_type,
                        "merchant_name": parsed_data.get("merchant_name", ""),
                        "total_amount": parsed_data.get("total_amount", 0.0),
                        "tax_amount": parsed_data.get("tax_amount", 0.0),
                        "quantity": parsed_data.get("quantity", 0.0),
                        "price_per_unit": parsed_data.get("price_per_unit", 0.0),
                        "date": parsed_data.get("date", datetime.now().strftime("%Y-%m-%d")),
                        "address": parsed_data.get("address", ""),
                        "vehicle_registration": parsed_data.get("vehicle_registration", ""),
                        "odometer_reading": parsed_data.get("odometer_reading", 0),
                        "charging_station_id": ""
                    }
                    
                    st.success("✓ Data parsed and populated!")
                    st.rerun()
                else:
                    st.error("❌ Could not extract text from image. Make sure Tesseract is properly installed.")
        
        elif input_type == "Capture Photo":
            st.markdown("---")
            st.write("Capture receipt photo using your device camera:")
            camera_photo = st.camera_input("Click to capture a photo")
            
            if camera_photo is not None:
                st.image(camera_photo, caption="Captured Receipt", use_column_width=True)
                
                image_bytes = camera_photo.read()
                
                with st.spinner("🔍 Extracting text from photo..."):
                    extracted_text = extract_text_from_image(image_bytes)
                
                if extracted_text:
                    st.success("✓ Text extracted successfully!")
                    st.write("**Extracted Text:**")
                    st.text(extracted_text)
                    
                    # Parse extracted text and populate form
                    parsed_data = parse_receipt_text(extracted_text)
                    
                    # Update receipt_data with parsed values
                    st.session_state.receipt_data = {
                        "fuel_type": st.session_state.current_fuel_type,
                        "merchant_name": parsed_data.get("merchant_name", ""),
                        "total_amount": parsed_data.get("total_amount", 0.0),
                        "tax_amount": parsed_data.get("tax_amount", 0.0),
                        "quantity": parsed_data.get("quantity", 0.0),
                        "price_per_unit": parsed_data.get("price_per_unit", 0.0),
                        "date": parsed_data.get("date", datetime.now().strftime("%Y-%m-%d")),
                        "address": parsed_data.get("address", ""),
                        "vehicle_registration": parsed_data.get("vehicle_registration", ""),
                        "odometer_reading": parsed_data.get("odometer_reading", 0),
                        "charging_station_id": ""
                    }
                    
                    st.success("✓ Data parsed and populated!")
                    st.rerun()
                else:
                    st.error("❌ Could not extract text from photo. Make sure Tesseract is properly installed.")
        
        elif input_type == "Upload JSON":
            st.markdown("---")
            st.write("Upload JSON file:")
            uploaded_json = st.file_uploader("Choose a JSON file", type=["json"])
            
            if uploaded_json is not None:
                try:
                    json_data = json.load(uploaded_json)
                    st.session_state.receipt_data = json_data
                    st.success("JSON loaded successfully!")
                    st.json(json_data)
                except Exception as e:
                    st.error(f"Error loading JSON: {str(e)}") 
    
    with col2:
        st.subheader("Data Preview")
        
        # Display current trip summary
        if st.session_state.current_trip["fillings"]:
            st.markdown("### Current Trip Summary")
            trip = st.session_state.current_trip
            fuel_unit = FUEL_TYPES[trip["fuel_type"]]['unit_abbrev']
            
            col_t1, col_t2, col_t3 = st.columns(3)
            with col_t1:
                st.metric("Fillings in Trip", len(trip["fillings"]))
            with col_t2:
                total_qty = sum(f.get("quantity", 0) for f in trip["fillings"])
                st.metric(f"Total Quantity ({fuel_unit})", f"{total_qty:.2f}")
            with col_t3:
                total_amt = sum(f.get("total_amount", 0) for f in trip["fillings"])
                st.metric("Trip Total (INR)", f"₹ {total_amt:,.2f}")
            
            # Show fillings in trip
            st.write("Fillings in this trip:")
            for i, filling in enumerate(trip["fillings"], 1):
                st.write(f"**{i}. {filling.get('merchant_name', 'N/A')}** - ₹{filling.get('total_amount', 0):.2f} ({filling.get('quantity', 0):.2f} {fuel_unit}) on {filling.get('date', 'N/A')}")
            
            st.markdown("---")
        
        # Display current data
        data = st.session_state.receipt_data
        fuel_type = data.get("fuel_type", st.session_state.current_fuel_type)
        fuel_unit = FUEL_TYPES[fuel_type]['unit_abbrev']
        
        col_m1, col_m2 = st.columns(2)
        with col_m1:
            st.metric("Station", data.get("merchant_name", "N/A"))
            st.metric("Total Amount (INR)", f"₹ {data.get('total_amount', 0):,.2f}")
            st.metric(f"Quantity ({fuel_unit})", f"{data.get('quantity', 0):.2f}")
        
        with col_m2:
            st.metric("Tax Amount (INR)", f"₹ {data.get('tax_amount', 0):,.2f}")
            st.metric(f"Price per {fuel_unit} (INR)", f"₹ {data.get('price_per_unit', 0):.2f}")
            st.metric("Vehicle Reg", data.get("vehicle_registration", "N/A"))
        
        st.markdown("---")
        st.write("Full Details:")
        st.json(st.session_state.receipt_data)
    
    # Action Buttons - Trip Management
    st.markdown("---")
    st.write("Trip Management:")
    
    col_btn1, col_btn2, col_btn3, col_btn4 = st.columns(4)
    
    with col_btn1:
        if st.button("Add to Trip", use_container_width=True):
            # Validate data
            if not st.session_state.receipt_data["merchant_name"]:
                st.error("Merchant name is required!")
            elif st.session_state.receipt_data["total_amount"] <= 0:
                st.error("Total amount must be greater than 0!")
            else:
                # Add filling to current trip
                filling = st.session_state.receipt_data.copy()
                st.session_state.current_trip["fillings"].append(filling)
                st.session_state.current_trip["fuel_type"] = st.session_state.current_fuel_type
                st.session_state.current_trip["vehicle_registration"] = filling.get("vehicle_registration", "")
                
                # Reset form
                st.session_state.receipt_data = get_fuel_schema(st.session_state.current_fuel_type)
                st.success("Filling added to trip!")
                st.rerun()
    
    with col_btn2:
        if st.button("Submit Trip", use_container_width=True):
            if not st.session_state.current_trip["fillings"]:
                st.error("Add at least one filling to the trip first!")
            else:
                # Validate last entry
                if not st.session_state.receipt_data["merchant_name"]:
                    st.error("Fill in current receipt details or add to trip first!")
                else:
                    # Calculate trip totals
                    trip_record = {
                        "trip_id": st.session_state.current_trip["trip_id"],
                        "fuel_type": st.session_state.current_trip["fuel_type"],
                        "vehicle_registration": st.session_state.current_trip["vehicle_registration"],
                        "start_date": st.session_state.current_trip["start_date"],
                        "total_fillings": len(st.session_state.current_trip["fillings"]),
                        "total_amount": sum(f.get("total_amount", 0) for f in st.session_state.current_trip["fillings"]),
                        "total_quantity": sum(f.get("quantity", 0) for f in st.session_state.current_trip["fillings"]),
                        "total_tax": sum(f.get("tax_amount", 0) for f in st.session_state.current_trip["fillings"]),
                        "fillings": st.session_state.current_trip["fillings"],
                        "submitted_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    }
                    st.session_state.submitted_records.append(trip_record)
                    
                    # Reset trip
                    st.session_state.current_trip = {
                        "trip_id": datetime.now().strftime("%Y%m%d_%H%M%S"),
                        "fuel_type": st.session_state.current_fuel_type,
                        "vehicle_registration": "",
                        "start_odometer": 0,
                        "end_odometer": 0,
                        "fillings": [],
                        "start_date": datetime.now().strftime("%Y-%m-%d")
                    }
                    st.success("Trip submitted successfully!")
                    st.balloons()
    
    with col_btn3:
        if st.button("Reset Trip", use_container_width=True):
            st.session_state.current_trip = {
                "trip_id": datetime.now().strftime("%Y%m%d_%H%M%S"),
                "fuel_type": st.session_state.current_fuel_type,
                "vehicle_registration": "",
                "start_odometer": 0,
                "end_odometer": 0,
                "fillings": [],
                "start_date": datetime.now().strftime("%Y-%m-%d")
            }
            st.session_state.receipt_data = get_fuel_schema(st.session_state.current_fuel_type)
            st.success("Trip reset!")
            st.rerun()
    
    with col_btn4:
        if st.button("Export JSON", use_container_width=True):
            json_str = json.dumps(st.session_state.receipt_data, indent=2)
            st.download_button(
                label="Download JSON",
                data=json_str,
                file_name=f"receipt_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json"
            )
    
    with col_btn3:
        if st.button("Clear Form", use_container_width=True):
            st.session_state.receipt_data = {
                "merchant_name": "",
                "total_amount": 0.0,
                "tax_amount": 0.0,
                "date": datetime.now().strftime("%Y-%m-%d"),
                "address": ""
            }
            st.rerun()

elif page == "View Records":
    st.subheader("Submitted Records")
    
    if not st.session_state.submitted_records:
        st.info("No records submitted yet. Go to 'Extract & Edit' to submit receipts.")
    else:
        # Display summary statistics
        col_s1, col_s2, col_s3, col_s4 = st.columns(4)
        
        total_records = len(st.session_state.submitted_records)
        total_amount = sum(r.get("total_amount", 0) for r in st.session_state.submitted_records)
        total_trips = sum(1 for r in st.session_state.submitted_records if "trip_id" in r)
        total_tax = sum(r.get("total_tax", 0) if "trip_id" in r else r.get("tax_amount", 0) for r in st.session_state.submitted_records)
        
        with col_s1:
            st.metric("Total Trips/Records", total_records)
        with col_s2:
            st.metric("Total Amount (INR)", f"₹ {total_amount:,.2f}")
        with col_s3:
            st.metric("Total Tax (INR)", f"₹ {total_tax:,.2f}")
        with col_s4:
            st.metric("Trips", total_trips)
        
        st.markdown("---")
        
        # Display records as table
        st.write("Trip and Filling Records:")
        
        # Prepare data for display
        display_data = []
        for record in st.session_state.submitted_records:
            if "trip_id" in record:
                # This is a trip record
                display_data.append({
                    "Type": "Trip",
                    "Trip ID": record.get("trip_id", "N/A"),
                    "Fuel Type": record.get("fuel_type", "N/A"),
                    "Vehicle": record.get("vehicle_registration", "N/A"),
                    "Fillings": record.get("total_fillings", 0),
                    "Total Amount (INR)": f"₹ {record.get('total_amount', 0):,.2f}",
                    "Total Quantity": f"{record.get('total_quantity', 0):.2f}",
                    "Date": record.get("start_date", "N/A"),
                    "Submitted": record.get("submitted_at", "N/A")
                })
            else:
                # This is an individual record
                display_data.append({
                    "Type": "Single",
                    "Trip ID": "-",
                    "Fuel Type": record.get("fuel_type", "N/A"),
                    "Vehicle": record.get("vehicle_registration", "N/A"),
                    "Fillings": 1,
                    "Total Amount (INR)": f"₹ {record.get('total_amount', 0):,.2f}",
                    "Total Quantity": f"{record.get('quantity', 0):.2f}",
                    "Date": record.get("date", "N/A"),
                    "Submitted": record.get("submitted_at", "N/A")
                })
        
        if display_data:
            df_display = pd.DataFrame(display_data)
            st.dataframe(df_display, use_container_width=True)
        
        st.markdown("---")
        
        # Show detailed trip information
        st.write("Trip Details:")
        for i, record in enumerate(st.session_state.submitted_records):
            if "trip_id" in record:
                with st.expander(f"Trip {record.get('trip_id', 'Unknown')} - {record.get('total_fillings', 0)} fillings"):
                    st.write(f"**Fuel Type**: {record.get('fuel_type', 'N/A')}")
                    st.write(f"**Vehicle**: {record.get('vehicle_registration', 'N/A')}")
                    st.write(f"**Total Amount**: ₹{record.get('total_amount', 0):,.2f}")
                    st.write(f"**Total Quantity**: {record.get('total_quantity', 0):.2f}")
                    st.write(f"**Total Tax**: ₹{record.get('total_tax', 0):,.2f}")
                    
                    st.write("**Fillings in this trip:**")
                    for j, filling in enumerate(record.get("fillings", []), 1):
                        st.write(f"{j}. {filling.get('merchant_name', 'N/A')} - ₹{filling.get('total_amount', 0):.2f} ({filling.get('quantity', 0):.2f})  on {filling.get('date', 'N/A')}")
        
        st.markdown("---")
        
        # Export all records
        col_exp1, col_exp2 = st.columns(2)
        
        with col_exp1:
            if st.button("Export All as JSON", use_container_width=True):
                json_str = json.dumps(st.session_state.submitted_records, indent=2)
                st.download_button(
                    label="Download All Records",
                    data=json_str,
                    file_name=f"receipts_all_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                    mime="application/json"
                )
        
        with col_exp2:
            if st.button("Export as CSV", use_container_width=True):
                csv_str = df_display.to_csv(index=False)
                st.download_button(
                    label="Download CSV",
                    data=csv_str,
                    file_name=f"receipts_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv"
                )
        
        # Delete record option
        st.markdown("---")
        st.write("Delete a Record:")
        record_idx = st.selectbox(
            "Select record to delete",
            range(len(st.session_state.submitted_records)),
            format_func=lambda i: f"{st.session_state.submitted_records[i]['merchant_name']} - {st.session_state.submitted_records[i]['date']}"
        )
        
        if st.button("Delete Selected Record", use_container_width=True):
            del st.session_state.submitted_records[record_idx]
            st.success("Record deleted!")
            st.rerun()

elif page == "Settings":
    st.subheader("Application Settings")
    
    # Tesseract OCR Information
    st.write("OCR Configuration (Tesseract):")
    st.info("""
        **Tesseract OCR** - A free, local OCR engine
        - No API key required
        - No internet connection needed
        - Fast processing for receipt images
        
        **Installation Note**: Tesseract must be installed on your system.
        - **Windows**: Download from https://github.com/UB-Mannheim/tesseract/wiki
        - **Mac**: `brew install tesseract`
        - **Linux**: `sudo apt-get install tesseract-ocr`
    """)
    
    st.markdown("---")
    
    col_set1, col_set2 = st.columns(2)
    
    with col_set1:
        st.write("Data Management:")
        
        if st.button("Clear All Records", use_container_width=True):
            st.session_state.submitted_records = []
            st.success("All records cleared!")
            st.rerun()
        
        if st.button("Download All Data", use_container_width=True):
            if st.session_state.submitted_records:
                json_str = json.dumps(st.session_state.submitted_records, indent=2)
                st.download_button(
                    label="Download Data",
                    data=json_str,
                    file_name=f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                    mime="application/json"
                )
    
    with col_set2:
        st.write("Import Data:")
        imported_file = st.file_uploader("Import records from JSON", type=["json"], key="import")
        
        if imported_file is not None:
            try:
                imported_data = json.load(imported_file)
                if isinstance(imported_data, list):
                    st.session_state.submitted_records.extend(imported_data)
                    st.success(f"Imported {len(imported_data)} records!")
                    st.rerun()
                else:
                    st.error("Invalid format. Expected a list of records.")
            except Exception as e:
                st.error(f"Error importing: {str(e)}")
    
    st.markdown("---")
    st.write("About:")
    st.info("""
        Receipt Data Extractor v3.0 (Tesseract Edition)
        
        Professional receipt and invoice management system for Indian businesses.
        Now powered by Tesseract OCR for fast, local text extraction.
        
        Features:
        - Multiple input sources (Manual, Image, Camera, JSON)
        - Tesseract OCR for fast text extraction (no API key needed)
        - Modular fuel type system (Petrol, Diesel, CNG, Electric, LPG)
        - Trip-based grouping for multiple fillings
        - Export to JSON and CSV formats
        - Batch record management
        - Data backup and recovery
        - Vehicle tracking with odometer readings
    """)

# Footer
st.markdown("---")
st.markdown("""
    <div style="text-align: center; color: #888; font-size: 12px;">
        <p>Receipt Data Extractor v1.0 | Built for Indian Businesses</p>
    </div>
""", unsafe_allow_html=True)
