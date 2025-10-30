import json
from typing import Dict, Any
from openai import OpenAI
from jsonschema import validate, ValidationError
from ..config import settings

def get_openai_client():
    """Get OpenAI client instance"""
    return OpenAI(api_key=settings.OPENAI_API_KEY)

SYSTEM_PROMPT = """[System] Ты — TechnicalEvaluatorAgent. На основе transcript и parsed_resume оцени hard skills. 
Вывод строго в JSON:
{ "level":"Junior|Middle|Senior", "strengths":[""], "weaknesses":[""], "score":0.0 }
Аргументация (bullets) должна быть в поле "justification": ["..."].
Не добавляй личные мнения о возрасте, поле или национальности."""

# JSON Schema for validation
TECH_EVAL_SCHEMA = {
    "type": "object",
    "properties": {
        "level": {"type": "string", "enum": ["Junior", "Middle", "Senior"]},
        "score": {"type": "number", "minimum": 0, "maximum": 100},
        "strengths": {"type": "array", "items": {"type": "string"}},
        "weaknesses": {"type": "array", "items": {"type": "string"}},
        "justification": {"type": "array", "items": {"type": "string"}}
    },
    "required": ["level", "score", "strengths", "weaknesses", "justification"]
}


async def evaluate_technical_skills(
    parsed_resume: Dict[str, Any],
    interview_transcript: Dict[str, Any],
    role: str
) -> Dict[str, Any]:
    """
    Evaluate candidate's technical skills
    
    Args:
        parsed_resume: Parsed resume data
        interview_transcript: Interview transcript and summary
        role: Position applied for
    
    Returns:
        Technical evaluation results
    """
    try:
        prompt = f"""Evaluate the technical skills of this candidate for the position: {role}

Resume:
{json.dumps(parsed_resume, ensure_ascii=False, indent=2)}

Interview:
{json.dumps(interview_transcript, ensure_ascii=False, indent=2)}

Provide a technical evaluation in JSON format with level (Junior/Middle/Senior), score (0-100), strengths, weaknesses, and justification."""
        
        client = get_openai_client()
        response = client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            max_tokens=1000
        )
        
        result_text = response.choices[0].message.content
        
        # Parse JSON
        evaluation = json.loads(result_text)
        
        # Validate against schema
        validate(instance=evaluation, schema=TECH_EVAL_SCHEMA)
        
        # Ensure score is in range
        if evaluation["score"] < 0:
            evaluation["score"] = 0
        elif evaluation["score"] > 100:
            evaluation["score"] = 100
        
        return evaluation
    except ValidationError as e:
        raise ValueError(f"LLM output validation failed: {e}")
    except json.JSONDecodeError as e:
        raise ValueError(f"Failed to parse LLM response as JSON: {e}")
    except Exception as e:
        raise ValueError(f"Error in technical evaluation: {e}")
