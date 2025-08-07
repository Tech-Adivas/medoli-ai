import requests
import base64
import json

def test_pdf_ocr_endpoint():
    """Test the /api/decode-report endpoint with PDF"""
    
    # 1. Convert PDF to base64
    with open("sample_report.pdf", "rb") as pdf_file:
        encoded_string = base64.b64encode(pdf_file.read()).decode("utf-8")
    
    # 2. Prepare the request
    url = "http://localhost:8000/api/decode-report"
    token = "iPYCGbmXiyZvYX68qDhWXst9cA8ZH6GWsSMAA89SWQI"
    
    payload = {
        "file_data": encoded_string,
        "file_type": "pdf",  # Changed to pdf
        "target_languages": ["en", "ta"]
    }
    
    headers = {
        "accept": "application/json",
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    # 3. Send the request
    try:
        response = requests.post(url, json=payload, headers=headers)
        
        # 4. Print the response
        print(f"Status Code: {response.status_code}")
        print("Response:")
        
        # Parse JSON properly
        data = response.json()
        if isinstance(data, list) and len(data) > 0:
            data = data[0]  # Get first item if it's a list
        
        # Pretty print the JSON
        print(json.dumps(data, indent=2))
        
        # Extract specific fields
        if isinstance(data, dict) and data.get('decoded_text'):
            print(f"\nExtracted Text (first 200 chars):")
            print(data['decoded_text'][:200] + "...")
        
    except Exception as e:
        print(f"Error: {e}")

# Run the test
if __name__ == "__main__":
    test_pdf_ocr_endpoint()