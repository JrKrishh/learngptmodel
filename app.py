"""
LearnGPT Lightweight - FastAPI Application
Main API server with all endpoints for the tutoring system
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, List, Optional, Any
import uvicorn
import json
import time

# Import our modules
from config import config
from models.router import router
from models.rag_system import rag_system
from models.tutor_llm import tutor_llm
from models.mastery_tracker import mastery_tracker
from models.tools import get_tools

# Initialize FastAPI app
app = FastAPI(
    title="LearnGPT Lightweight",
    description="Ultra-efficient tutoring system for GTX 1050 Ti",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models for API requests/responses
class QuestionRequest(BaseModel):
    question: str
    student_id: str
    mode: str = "practice"

class ClassificationResponse(BaseModel):
    subject: str
    chapter: str
    skills: List[str]
    difficulty: int
    confidence: float

class TutorResponse(BaseModel):
    mode: str
    blocks: List[Dict[str, str]]
    citations: List[Dict[str, str]]
    tags: List[str]
    next_suggestion: Dict[str, str]

class AttemptRequest(BaseModel):
    student_id: str
    skill: str
    subject: str
    question: str
    answer: Optional[str] = None
    correct: bool
    difficulty: int = 1
    misconceptions: Optional[List[str]] = None

class ProgressResponse(BaseModel):
    total_skills: int
    avg_mastery: float
    total_attempts: int
    total_correct: int
    accuracy_rate: float
    subject_breakdown: Dict[str, Dict]
    recent_activity: List[Dict]

# Health check endpoint
@app.get("/")
async def root():
    return {
        "message": "LearnGPT Lightweight API",
        "version": "1.0.0",
        "status": "running",
        "hardware": "GTX 1050 Ti optimized"
    }

# Health check endpoint
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": time.time(),
        "components": {
            "router": "active",
            "rag_system": "active",
            "tutor_llm": "active",
            "mastery_tracker": "active"
        }
    }

# Route classification endpoint
@app.post("/api/route", response_model=ClassificationResponse)
async def classify_question(request: QuestionRequest):
    """
    Classify a question to determine subject, chapter, skills, and difficulty
    """
    try:
        classification = router.classify_question(request.question)
        
        return ClassificationResponse(
            subject=classification["subject"],
            chapter=classification["chapter"],
            skills=classification["skills"],
            difficulty=classification["difficulty"],
            confidence=classification["confidence"]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Classification failed: {str(e)}")

# Content retrieval endpoint
@app.post("/api/retrieve")
async def retrieve_content(request: QuestionRequest):
    """
    Retrieve relevant CBSE content for a question
    """
    try:
        # First classify the question
        classification = router.classify_question(request.question)
        
        # Retrieve relevant content
        content = rag_system.retrieve(
            query=request.question,
            subject=classification["subject"],
            chapter=classification["chapter"]
        )
        
        # Get citations
        citations = rag_system.get_citations(content)
        
        return {
            "content": content,
            "citations": citations,
            "classification": classification
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Retrieval failed: {str(e)}")

# Main tutoring endpoint
@app.post("/api/tutor", response_model=TutorResponse)
async def tutor_question(request: QuestionRequest):
    """
    Generate structured tutoring response: probe → hint → solution-outline
    """
    try:
        # Step 1: Classify the question
        classification = router.classify_question(request.question)
        
        # Step 2: Retrieve relevant content
        content = rag_system.retrieve(
            query=request.question,
            subject=classification["subject"],
            chapter=classification["chapter"]
        )
        
        # Step 3: Switch to subject-specific adapter
        tutor_llm.switch_adapter(classification["subject"])
        
        # Step 4: Generate tutoring response
        response = tutor_llm.generate_response(
            question=request.question,
            context=content,
            mode=request.mode
        )
        
        return TutorResponse(**response)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Tutoring failed: {str(e)}")

# Grading endpoint
@app.post("/api/grade")
async def grade_answer(request: AttemptRequest):
    """
    Grade student answers and provide feedback
    """
    try:
        # For now, use simple grading based on the correct flag
        # In a full implementation, this would use more sophisticated grading
        
        grade_result = {
            "correct": request.correct,
            "score": 1.0 if request.correct else 0.0,
            "feedback": "Correct!" if request.correct else "Incorrect. Try again.",
            "difficulty": request.difficulty,
            "misconceptions": request.misconceptions or []
        }
        
        return grade_result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Grading failed: {str(e)}")

# Attempt tracking endpoint
@app.post("/api/attempt")
async def track_attempt(request: AttemptRequest):
    """
    Track student attempt and update mastery levels
    """
    try:
        # Update mastery level
        new_mastery = mastery_tracker.update_mastery(
            student_id=request.student_id,
            skill=request.skill,
            subject=request.subject,
            correct=request.correct,
            difficulty=request.difficulty,
            misconceptions=request.misconceptions
        )
        
        # Get next skill suggestion
        next_skill = mastery_tracker.suggest_next_skill(
            student_id=request.student_id,
            subject=request.subject
        )
        
        return {
            "success": True,
            "new_mastery": new_mastery,
            "next_suggestion": next_skill,
            "message": "Attempt tracked successfully"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Attempt tracking failed: {str(e)}")

# Progress tracking endpoint
@app.get("/api/progress/{student_id}", response_model=ProgressResponse)
async def get_progress(student_id: str, subject: Optional[str] = None):
    """
    Get student progress summary
    """
    try:
        progress = mastery_tracker.get_progress_summary(student_id)
        
        # Filter by subject if specified
        if subject:
            progress["subject_breakdown"] = {
                subject: progress["subject_breakdown"].get(subject, {})
            }
        
        return ProgressResponse(**progress)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Progress retrieval failed: {str(e)}")

# Skill mastery endpoint
@app.get("/api/mastery/{student_id}")
async def get_mastery(student_id: str, subject: Optional[str] = None):
    """
    Get mastery levels for all skills or subject-specific skills
    """
    try:
        mastery_levels = mastery_tracker.get_skill_progress(student_id, subject)
        return {
            "student_id": student_id,
            "subject": subject,
            "mastery_levels": mastery_levels
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Mastery retrieval failed: {str(e)}")

# Misconception tracking endpoint
@app.get("/api/misconceptions/{student_id}")
async def get_misconceptions(student_id: str, skill: Optional[str] = None):
    """
    Get misconception data for a student
    """
    try:
        misconceptions = mastery_tracker.get_misconceptions(student_id, skill)
        return {
            "student_id": student_id,
            "skill": skill,
            "misconceptions": misconceptions
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Misconception retrieval failed: {str(e)}")

# Learning recommendations endpoint
@app.get("/api/recommendations/{student_id}")
async def get_recommendations(student_id: str, subject: str):
    """
    Get personalized learning recommendations
    """
    try:
        recommendations = mastery_tracker.get_learning_recommendations(student_id, subject)
        return {
            "student_id": student_id,
            "subject": subject,
            "recommendations": recommendations
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Recommendations failed: {str(e)}")

# Math tools endpoint
@app.post("/api/tools/math")
async def math_tools(request: Dict[str, Any]):
    """
    Access mathematical tools (solver, calculator, etc.)
    """
    try:
        tools = get_tools()
        math_solver = tools["math_solver"]
        
        tool_type = request.get("type")
        
        if tool_type == "solve_equation":
            equation = request.get("equation")
            variable = request.get("variable", "x")
            result = math_solver.solve_equation(equation, variable)
            
        elif tool_type == "calculate":
            expression = request.get("expression")
            result = math_solver.calculate_expression(expression)
            
        else:
            raise HTTPException(status_code=400, detail="Invalid tool type")
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Math tool failed: {str(e)}")

# Unit conversion endpoint
@app.post("/api/tools/units")
async def unit_tools(request: Dict[str, Any]):
    """
    Access unit conversion and validation tools
    """
    try:
        tools = get_tools()
        unit_checker = tools["unit_checker"]
        
        tool_type = request.get("type")
        
        if tool_type == "convert":
            value = request.get("value")
            from_unit = request.get("from_unit")
            to_unit = request.get("to_unit")
            result = unit_checker.convert_units(value, from_unit, to_unit)
            
        elif tool_type == "validate":
            expression = request.get("expression")
            result = unit_checker.validate_units(expression)
            
        else:
            raise HTTPException(status_code=400, detail="Invalid tool type")
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Unit tool failed: {str(e)}")

# Formula library endpoint
@app.post("/api/tools/formulas")
async def formula_tools(request: Dict[str, Any]):
    """
    Access formula library and solver
    """
    try:
        tools = get_tools()
        formula_library = tools["formula_library"]
        
        tool_type = request.get("type")
        
        if tool_type == "search":
            query = request.get("query")
            result = formula_library.search_formulas(query)
            
        elif tool_type == "solve":
            formula_name = request.get("formula_name")
            subject = request.get("subject")
            known_values = request.get("known_values", {})
            result = formula_library.solve_formula(formula_name, subject, known_values)
            
        else:
            raise HTTPException(status_code=400, detail="Invalid tool type")
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Formula tool failed: {str(e)}")

# Batch processing endpoint
@app.post("/api/batch")
async def batch_process(requests: List[QuestionRequest]):
    """
    Process multiple questions efficiently
    """
    try:
        results = []
        
        for request in requests:
            # Classify
            classification = router.classify_question(request.question)
            
            # Retrieve content
            content = rag_system.retrieve(
                query=request.question,
                subject=classification["subject"],
                chapter=classification["chapter"]
            )
            
            # Generate response
            tutor_llm.switch_adapter(classification["subject"])
            response = tutor_llm.generate_response(
                question=request.question,
                context=content,
                mode=request.mode
            )
            
            results.append({
                "question": request.question,
                "classification": classification,
                "response": response
            })
        
        return {
            "processed": len(results),
            "results": results
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Batch processing failed: {str(e)}")

# System status endpoint
@app.get("/api/status")
async def system_status():
    """
    Get system status and resource usage
    """
    try:
        import psutil
        import torch
        
        # Get system resources
        cpu_percent = psutil.cpu_percent()
        memory = psutil.virtual_memory()
        
        # Get GPU info if available
        gpu_info = {}
        if torch.cuda.is_available():
            gpu_info = {
                "available": True,
                "device_count": torch.cuda.device_count(),
                "current_device": torch.cuda.current_device(),
                "device_name": torch.cuda.get_device_name(),
                "memory_allocated": torch.cuda.memory_allocated() / 1024**3,  # GB
                "memory_reserved": torch.cuda.memory_reserved() / 1024**3,  # GB
            }
        else:
            gpu_info = {"available": False}
        
        return {
            "timestamp": time.time(),
            "system": {
                "cpu_percent": cpu_percent,
                "memory_percent": memory.percent,
                "memory_available": memory.available / 1024**3,  # GB
            },
            "gpu": gpu_info,
            "components": {
                "router": "active",
                "rag_system": "active",
                "tutor_llm": "active",
                "mastery_tracker": "active"
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Status check failed: {str(e)}")

if __name__ == "__main__":
    uvicorn.run(
        "app:app",
        host=config.HOST,
        port=config.PORT,
        reload=True,
        log_level="info"
    )
