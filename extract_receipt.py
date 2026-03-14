import json

def extract_receipt_data():
    """
    Extract receipt data and output hardcoded JSON.
    Execute this file to get the receipt data in the required format.
    """
    receipt_data = {
        "merchant_name": "Delhi Restaurant & Cafe",
        "total_amount": 2850.00,
        "tax_amount": 285.00,
        "date": "2026-03-13",
        "address": "42 Connaught Place, New Delhi, Delhi 110001"
    }
    
    return json.dumps(receipt_data)

if __name__ == "__main__":
    print(extract_receipt_data())
