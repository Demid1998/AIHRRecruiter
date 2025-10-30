from typing import Dict, Any
from sqlalchemy.orm import Session
from ..models.candidate import Candidate
from .resume_parser import parse_resume
from .technical_evaluator import evaluate_technical_skills
from .culture_fit import evaluate_culture_fit
from .report_generator import generate_report


async def process_candidate(
    candidate_id: int,
    resume_bytes: bytes,
    resume_type: str,
    interview_data: Dict[str, Any],
    db: Session
) -> Dict[str, Any]:
    """
    Orchestrate the complete candidate evaluation workflow
    
    This is the SupervisorAgent that coordinates all other agents:
    1. ResumeParserAgent
    2. InterviewAgent (data passed in)
    3. TechnicalEvaluatorAgent
    4. CultureFitAgent
    5. ReportGeneratorAgent
    
    Args:
        candidate_id: Database ID of candidate
        resume_bytes: Resume file content
        resume_type: 'pdf' or 'docx'
        interview_data: Interview transcript and summary
        db: Database session
    
    Returns:
        Complete evaluation state
    """
    try:
        # Get candidate from database
        candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
        if not candidate:
            raise ValueError(f"Candidate {candidate_id} not found")
        
        role = candidate.role_applied or "Unknown Position"
        
        # Step 1: Parse Resume
        print(f"[Orchestrator] Step 1: Parsing resume for candidate {candidate_id}")
        parsed_resume = await parse_resume(resume_bytes, resume_type)
        
        # Step 2: Technical Evaluation
        print(f"[Orchestrator] Step 2: Evaluating technical skills")
        tech_eval = await evaluate_technical_skills(
            parsed_resume=parsed_resume,
            interview_transcript=interview_data,
            role=role
        )
        
        # Step 3: Culture Fit Evaluation
        print(f"[Orchestrator] Step 3: Evaluating culture fit")
        culture_fit = await evaluate_culture_fit(
            interview_transcript=interview_data
        )
        
        # Step 4: Generate Final Report
        print(f"[Orchestrator] Step 4: Generating final report")
        final_report = await generate_report(
            parsed_resume=parsed_resume,
            interview_transcript=interview_data,
            tech_eval=tech_eval,
            culture_fit=culture_fit,
            role=role
        )
        
        # Step 5: Update candidate in database
        print(f"[Orchestrator] Step 5: Updating database")
        candidate.parsed_resume = parsed_resume
        candidate.interview_json = interview_data
        candidate.ai_report = final_report
        candidate.status = "screening"
        
        if candidate.email is None and parsed_resume.get("contact", {}).get("email"):
            candidate.email = parsed_resume["contact"]["email"]
        
        if candidate.name is None and parsed_resume.get("name"):
            candidate.name = parsed_resume["name"]
        
        db.commit()
        
        # Return complete state
        return {
            "candidate_id": candidate_id,
            "status": "success",
            "resume_parsed": parsed_resume,
            "transcript": interview_data,
            "tech_eval": tech_eval,
            "culture_fit": culture_fit,
            "report": final_report
        }
    
    except Exception as e:
        print(f"[Orchestrator] Error: {e}")
        
        # Update candidate status to error
        candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
        if candidate:
            candidate.status = "new"
            if not candidate.ai_report:
                candidate.ai_report = {}
            candidate.ai_report["error"] = str(e)
            db.commit()
        
        raise ValueError(f"Orchestrator error: {e}")
