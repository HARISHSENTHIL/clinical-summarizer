import os
import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

EXTRACTION_PROMPT = """You are a clinical documentation assistant. Analyze this doctor-patient consultation transcript and extract structured clinical information.

TRANSCRIPT:
{transcript}

Extract and return ONLY a valid JSON object with this exact structure:
{{
    "symptoms": [
        {{
            "name": "symptom name",
            "duration": "duration or null",
            "severity": "mild/moderate/severe or null",
            "triggers": ["trigger1", "trigger2"],
            "relieving_factors": ["factor1", "factor2"],
            "associated_symptoms": ["symptom1", "symptom2"]
        }}
    ],
    "family_history": [
        {{
            "relation": "father/mother/sibling/etc",
            "condition": "medical condition"
        }}
    ],
    "social_history": {{
        "smoking": "status or Not mentioned",
        "alcohol": "status or Not mentioned",
        "caffeine": "status or Not mentioned",
        "sleep": "quality description or Not mentioned",
        "stress": "level description or Not mentioned"
    }},
    "risk_factors": ["risk factor 1", "risk factor 2"],
    "recommended_tests": ["test 1", "test 2"],
    "clinical_summary": "A concise 2-3 sentence clinical summary of the consultation"
}}

RULES:
1. Only extract information EXPLICITLY stated or CLEARLY implied in the transcript
2. Use "Not mentioned" for missing social history fields
3. Use empty arrays [] for missing list fields
4. Be precise and clinical in the summary
5. Return ONLY the JSON object, no additional text or markdown"""


class ClinicalExtractor:
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
        self.model = os.getenv("MODEL_NAME", "gpt-4o")
        
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY not found in environment variables")
        
        self.client = OpenAI(
            api_key=self.api_key,
            base_url=self.base_url
        )
    
    def extract(self, transcript: str) -> dict:
        """Extract clinical information from transcript."""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a clinical documentation assistant. Always respond with valid JSON only."
                    },
                    {
                        "role": "user",
                        "content": EXTRACTION_PROMPT.format(transcript=transcript)
                    }
                ],
                temperature=0.1,
                max_tokens=2000
            )
            
            result_text = response.choices[0].message.content.strip()
            
            if result_text.startswith("```"):
                result_text = result_text.split("```")[1]
                if result_text.startswith("json"):
                    result_text = result_text[4:]
                result_text = result_text.strip()
            
            result = json.loads(result_text)
            return result
            
        except json.JSONDecodeError as e:
            return {"error": f"Failed to parse JSON response: {str(e)}"}
        except Exception as e:
            return {"error": f"Extraction failed: {str(e)}"}