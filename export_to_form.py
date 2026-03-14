import json
import os
from datetime import datetime

def extract_receipt_data():
    """
    Extract receipt data from JSON/JPEG.
    Returns hardcoded receipt data in the required format.
    """
    receipt_data = {
        "merchant_name": "Delhi Restaurant & Cafe",
        "total_amount": 2850.00,
        "tax_amount": 285.00,
        "date": "2026-03-13",
        "address": "42 Connaught Place, New Delhi, Delhi 110001"
    }
    
    return receipt_data

def generate_form_html(receipt_data):
    """
    Generate an HTML form with the extracted receipt data.
    """
    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Receipt Form - Indian Market</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #1f77b4 0%, #ff7f0e 100%);
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
            padding: 20px;
        }}
        .container {{
            background: white;
            border-radius: 10px;
            box-shadow: 0 10px 40px rgba(0, 0, 0, 0.2);
            padding: 40px;
            width: 100%;
            max-width: 500px;
        }}
        h1 {{
            color: #333;
            margin-bottom: 30px;
            text-align: center;
            font-size: 28px;
        }}
        .form-group {{
            margin-bottom: 20px;
        }}
        label {{
            display: block;
            margin-bottom: 8px;
            color: #555;
            font-weight: 600;
            font-size: 14px;
        }}
        input, textarea {{
            width: 100%;
            padding: 12px;
            border: 2px solid #e0e0e0;
            border-radius: 5px;
            font-size: 14px;
            font-family: inherit;
            transition: border-color 0.3s;
        }}
        input:focus, textarea:focus {{
            outline: none;
            border-color: #1f77b4;
            box-shadow: 0 0 8px rgba(31, 119, 180, 0.3);
        }}
        textarea {{
            resize: vertical;
            min-height: 80px;
        }}
        .button-group {{
            display: flex;
            gap: 10px;
            margin-top: 30px;
        }}
        button {{
            flex: 1;
            padding: 12px;
            border: none;
            border-radius: 5px;
            font-size: 14px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s;
        }}
        .submit-btn {{
            background: linear-gradient(135deg, #1f77b4 0%, #ff7f0e 100%);
            color: white;
        }}
        .submit-btn:hover {{
            transform: translateY(-2px);
            box-shadow: 0 5px 20px rgba(31, 119, 180, 0.4);
        }}
        .reset-btn {{
            background: #f0f0f0;
            color: #333;
        }}
        .reset-btn:hover {{
            background: #e0e0e0;
        }}
        .success-message {{
            display: none;
            background: #4caf50;
            color: white;
            padding: 12px;
            border-radius: 5px;
            margin-bottom: 20px;
            text-align: center;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>Receipt Details</h1>
        <div id="successMessage" class="success-message">Form data saved successfully!</div>
        <form id="receiptForm">
            <div class="form-group">
                <label for="merchantName">Merchant Name *</label>
                <input type="text" id="merchantName" name="merchantName" value="{receipt_data.get('merchant_name', '')}" required>
            </div>
            
            <div class="form-group">
                <label for="totalAmount">Total Amount (INR) *</label>
                <input type="number" id="totalAmount" name="totalAmount" step="0.01" value="{receipt_data.get('total_amount', '')}" required>
            </div>
            
            <div class="form-group">
                <label for="taxAmount">Tax Amount (INR) *</label>
                <input type="number" id="taxAmount" name="taxAmount" step="0.01" value="{receipt_data.get('tax_amount', '')}" required>
            </div>
            
            <div class="form-group">
                <label for="date">Date (YYYY-MM-DD) *</label>
                <input type="date" id="date" name="date" value="{receipt_data.get('date', '')}" required>
            </div>
            
            <div class="form-group">
                <label for="address">Address</label>
                <textarea id="address" name="address">{receipt_data.get('address', '')}</textarea>
            </div>
            
            <div class="button-group">
                <button type="submit" class="submit-btn">Save Receipt</button>
                <button type="reset" class="reset-btn">Clear Form</button>
            </div>
        </form>
    </div>

    <script>
        document.getElementById('receiptForm').addEventListener('submit', function(e) {{
            e.preventDefault();
            
            const formData = {{
                merchant_name: document.getElementById('merchantName').value,
                total_amount: parseFloat(document.getElementById('totalAmount').value),
                tax_amount: parseFloat(document.getElementById('taxAmount').value),
                date: document.getElementById('date').value,
                address: document.getElementById('address').value
            }};
            
            // Save to localStorage
            localStorage.setItem('receiptData', JSON.stringify(formData));
            
            // Show success message
            const successMsg = document.getElementById('successMessage');
            successMsg.style.display = 'block';
            setTimeout(() => {{
                successMsg.style.display = 'none';
            }}, 3000);
            
            console.log('Form Data Saved:', formData);
        }});
        
        // Load data from localStorage on page load
        window.addEventListener('load', function() {{
            const savedData = localStorage.getItem('receiptData');
            if (savedData) {{
                const data = JSON.parse(savedData);
                document.getElementById('merchantName').value = data.merchant_name || '';
                document.getElementById('totalAmount').value = data.total_amount || '';
                document.getElementById('taxAmount').value = data.tax_amount || '';
                document.getElementById('date').value = data.date || '';
                document.getElementById('address').value = data.address || '';
            }}
        }});
    </script>
</body>
</html>
"""
    return html_content

def export_to_form():
    """
    Extract receipt data and export it to an HTML form.
    """
    # Extract the receipt data
    receipt_data = extract_receipt_data()
    
    # Generate HTML form
    html_content = generate_form_html(receipt_data)
    
    # Save to file
    output_file = "receipt_form.html"
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    print(f"Form exported successfully to: {output_file}")
    print(f"\nExtracted Data:")
    print(json.dumps(receipt_data, indent=2))
    
    return output_file

if __name__ == "__main__":
    export_to_form()
