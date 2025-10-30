import json
from typing import Dict, Any
from openai import OpenAI
from jsonschema import validate, ValidationError
from ..config import settings

def get_openai_client():
    """Get OpenAI client instance"""
    return OpenAI(api_key=settings.OPENAI_API_KEY)

SYSTEM_PROMPT = """[System] Ты — CultureFitAgent. Анализируй soft skills из transcript. 
Вывод:
{ "fit_score":0.0, "traits":["communication","teamwork"], "summary":"" }
Не делать дискриминационных суждений."""

# JSON Schema for validation
CULTURE_FIT_SCHEMA = {
    "type": "object",
    "properties": {
        "fit_score": {"type": "number", "minimum": 0, "maximum": 1},
        "traits": {"type": "array", "items": {"type": "string"}},
        "summary": {"type": "string"}
    },
    "required": ["fit_score", "traits", "summary"]
}


async def evaluate_culture_fit(
    interview_transcript: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Evaluate candidate's culture fit and soft skills
    
    Args:
        interview_transcript: Interview transcript and summary
    
    Returns:
        Culture fit evaluation results
    """
    try:
        prompt = f"""Analyze the soft skills and culture fit based on this interview:

{json.dumps(interview_transcript, ensure_ascii=False, indent=2)}

Provide a culture fit evaluation in JSON format with fit_score (0.0-1.0), traits array, and summary."""
        
        client = get_openai_client()
        response = client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            max_tokens=800
        )
        
        result_text = response.choices[0].message.content
        
        # Parse JSON
        evaluation = json.loads(result_text)
        
        # Validate against schema
        validate(instance=evaluation, schema=CULTURE_FIT_SCHEMA)
        
        # Ensure fit_score is in range
        if evaluation["fit_score"] < 0:
            evaluation["fit_score"] = 0.0
        elif evaluation["fit_score"] > 1:
            evaluation["fit_score"] = 1.0
        
        return evaluation
    except ValidationError as e:
        raise ValueError(f"LLM output validation failed: {e}")
    except json.JSONDecodeError as e:
        raise ValueError(f"Failed to parse LLM response as JSON: {e}")
    except Exception as e:
        raise ValueError(f"Error in culture fit evaluation: {e}")
