import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import asyncio
from app.services.multi_provider_ai import MultiProviderAIManager, ModelType, TaskCategory, ModelProvider, ModelConfig

LONG_PROMPT = """THE COMPLETE BLOOD COUNT SAMPLE REPORT\n\nDifferent laboratories generate reports that can vary greatly in appearance and in the order and kind of\ninformation included. This is one example of what a lab report for a Complete Blood Count may look like.\nNames and places used have been made up for illustrative purposes only. The numbered key to the right\n\nexplains a few of the report elements.\n\nOse Medical Center, Dept. of Pathology Report Date/Time:\n\n123 University Way, City, ST 12345 02/10/2014 16:40 [ 2)\nName: Doe, John Q. Age/Sex: | 73/M DOB: 01/01/1941\nPatient ID: 987654321 Status: -)) Routine\nOrdering Dr: | Smith, Peter MD Physician Copy for: Smith, Jane MD\n\n@ SPEC #: 223456 Collection Date/Time: 02/10/14 | 14:30\n\nReceived Date/Time: 02/10/14 | 15:00\nSPECIMEN: Whole blood\nORDERED: Complete Blood Count and White Blood Cell Differential\nQUERIES: [Comments and testing instructions]\n\n13) Normal Oincu 'Flag Units Reference Range\n\nCOMPLETE BLOOD COUNT\n\nWhite Blood Cell (WBC) 6.9 K/mcL. 4.8-10.8\nRed Blood Cell (RBC) Te [i M/mcL 4.76.1\nHemoglobin (HB/Hgb)) 6.5 as g/dl. 14.0-18.0\nHematocrit (HCT) A9.5 is % 42-52\nMean Cell Volume (MCV) 109.6 H fl 80-100\nMean Cell Hemoglobin (MCH) 36.5 H pg 27.0-32.0\nMean Cell Hb Conc (MCHC) 33.3 g/dL. 32.0-36.0\nRed Cell Dist Width (RDW) 16.0 H % 11.5-14.5\nPlatelet count 180 K/meL. 150-450\nMean Platelet Volume 7.9 fl 7.5-11.0\nWBC Differential\nNeutrophil (Neut) 50 % 33-73\n\n| Lymphocyte (Lymph) 36 % 13-52\nMonocyte (Mono) 8 % 0-10\nEosinophil (Eos) 5 % 0-5\nBasophil (Baso) i % 0-2\nNeutrophil, Absolute 3.5 K/mcL. 1.8-7.8\n\n| Lymphocyte, Absolute 25 K/mcL. 1.04.8\nMonocyte, Absolute 0.6 K/mcL. 0-0.8\nEosinophil, Absolute 0.4 K/mcL. 0-0.45\nBasophil, Absolute 0.1 K/mcL. 0-0.2\n\nFlag Key: L= Abnormal Low, H= Abnormal High, **= critical value\n\nComment: **Hgb of 6.5 and Hct of 19.5 reported to Dr. J Smith at 15:20 on 2/10/14 by M. Peters (13)\n\n** END OF REPORT **"""

async def debug_medical_analysis():
    print("\n--- Debugging configs for MEDICAL_ANALYSIS and MEDICAL_DIAGNOSIS ---")
    ai_manager = MultiProviderAIManager()
    await ai_manager.initialize()

    print(f"Health status: {ai_manager.health_status}")
    print(f"Model configs for MEDICAL_ANALYSIS: {ai_manager.model_configs.get(ModelType.MEDICAL_ANALYSIS, [])}")
    print(f"Provider rankings for MEDICAL_DIAGNOSIS: {ai_manager.provider_rankings.get(TaskCategory.MEDICAL_DIAGNOSIS, [])}")

    available_configs = ai_manager._get_available_configs(ModelType.MEDICAL_ANALYSIS, TaskCategory.MEDICAL_DIAGNOSIS)
    print(f"Available configs: {available_configs}")
    if available_configs:
        print(f"Best config: {available_configs[0]}")
        print(f"Best provider: {available_configs[0].provider}")
        print(f"Best model: {available_configs[0].model_name}")

    print("\n--- Direct Google call with long prompt ---")
    # Try direct call to Google with long prompt
    try:
        config = ModelConfig(
            provider=ModelProvider.GOOGLE,
            model_name="gemini-2.5-pro",
            temperature=0.7
        )
        response = await ai_manager._call_provider_async(
            prompt=LONG_PROMPT,
            config=config,
            model_type=ModelType.MEDICAL_ANALYSIS,
            context=None,
            language="en"
        )
        print(f"Google response: {response.content}")
        print(f"Provider: {response.provider}")
        print(f"Confidence: {response.confidence}")
        print(f"Model used: {response.model_used}")
    except Exception as e:
        print(f"Error in direct Google call: {e}")

if __name__ == "__main__":
    asyncio.run(debug_medical_analysis()) 