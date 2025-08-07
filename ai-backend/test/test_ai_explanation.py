import sys
import os
# Add the parent directory (ai-backend) to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
print("sys.path:", sys.path)
import requests
import json
import asyncio
from app.core.config import settings
from app.services.ai_core import MultiProviderAIManager, ModelType

def test_ai_explanation():
    """Test the AI explanation endpoint"""
    
    print("Starting test_ai_explanation()")
    # Your decoded text from the previous OCR test
    decoded_text = """THE COMPLETE BLOOD COUNT SAMPLE REPORT

Different laboratories generate reports that can vary greatly in appearance and in the order and kind of
information included. This is one example of what a lab report for a Complete Blood Count may look like.
Names and places used have been made up for illustrative purposes only. The numbered key to the right

explains a few of the report elements.

Ose Medical Center, Dept. of Pathology Report Date/Time:

123 University Way, City, ST 12345 02/10/2014 16:40 [ 2)
Name: Doe, John Q. Age/Sex: | 73/M DOB: 01/01/1941
Patient ID: 987654321 Status: -)) Routine
Ordering Dr: | Smith, Peter MD Physician Copy for: Smith, Jane MD

@ SPEC #: 223456 Collection Date/Time: 02/10/14 | 14:30

Received Date/Time: 02/10/14 | 15:00
SPECIMEN: Whole blood
ORDERED: Complete Blood Count and White Blood Cell Differential
QUERIES: [Comments and testing instructions]

13) Normal Oincu 'Flag Units Reference Range

COMPLETE BLOOD COUNT

White Blood Cell (WBC) 6.9 K/mcL. 4.8-10.8
Red Blood Cell (RBC) Te [i M/mcL 4.76.1
Hemoglobin (HB/Hgb)) 6.5 as g/dl. 14.0-18.0
Hematocrit (HCT) A9.5 is % 42-52
Mean Cell Volume (MCV) 109.6 H fl 80-100
Mean Cell Hemoglobin (MCH) 36.5 H pg 27.0-32.0
Mean Cell Hb Conc (MCHC) 33.3 g/dL. 32.0-36.0
Red Cell Dist Width (RDW) 16.0 H % 11.5-14.5
Platelet count 180 K/meL. 150-450
Mean Platelet Volume 7.9 fl 7.5-11.0
WBC Differential
Neutrophil (Neut) 50 % 33-73

| Lymphocyte (Lymph) 36 % 13-52
Monocyte (Mono) 8 % 0-10
Eosinophil (Eos) 5 % 0-5
Basophil (Baso) i % 0-2
Neutrophil, Absolute 3.5 K/mcL. 1.8-7.8

| Lymphocyte, Absolute 25 K/mcL. 1.04.8
Monocyte, Absolute 0.6 K/mcL. 0-0.8
Eosinophil, Absolute 0.4 K/mcL. 0-0.45
Basophil, Absolute 0.1 K/mcL. 0-0.2

Flag Key: L= Abnormal Low, H= Abnormal High, **= critical value

Comment: **Hgb of 6.5 and Hct of 19.5 reported to Dr. J Smith at 15:20 on 2/10/14 by M. Peters (13)

** END OF REPORT **"""
    
    url = "http://localhost:8000/api/explain-report"
    token = "iPYCGbmXiyZvYX68qDhWXst9cA8ZH6GWsSMAA89SWQI"
    
    payload = {
        "decoded_text": decoded_text,
        "language": "en"  # or "ta" for Tamil
    }
    
    headers = {
        "accept": "application/json",
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    try:
        response = requests.post(url, json=payload, headers=headers, timeout=10)
        print(f"Status Code: {response.status_code}")
        
        data = response.json()
        print("AI Explanation:")
        print(json.dumps(data, indent=2))
        
    except Exception as e:
        print(f"Error: {e}")

async def test_provider(provider_name):
    try:
        ai_manager = MultiProviderAIManager()
        await ai_manager.initialize()  # Initialize the manager
        
        response = await ai_manager.generate_response(
            prompt="Say hello",
            model_type=ModelType.CHAT,
            language="en"
        )
        print(f"{provider_name} response: {response.content} (provider: {response.provider}, confidence: {response.confidence})")
    except Exception as e:
        print(f"{provider_name} error: {e}")

if __name__ == "__main__":
    async def main():
        test_ai_explanation()
        for provider in ["google", "cohere"]:
            await test_provider(provider)
    
    asyncio.run(main()) 