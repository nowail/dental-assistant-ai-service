"""
AI Service for Dental Assistant
FastAPI microservice that generates AI responses for dental patient queries
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
import os
from dotenv import load_dotenv
import logging

from ai_providers import get_ai_provider

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Dental Assistant AI Service",
    description="AI-powered service for generating dental assistant responses",
    version="1.0.0"
)

# CORS configuration
cors_origins = os.getenv("CORS_ORIGINS", "http://localhost:3000,http://localhost:5000").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request/Response models
class PatientContext(BaseModel):
    """Patient context information"""
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    date_of_birth: Optional[str] = None
    medical_notes: Optional[str] = None

class GenerateRequest(BaseModel):
    """Request model for AI generation"""
    message: str = Field(..., min_length=1, description="User's message")
    patient_context: Optional[PatientContext] = Field(None, description="Patient context information")

class GenerateResponse(BaseModel):
    """Response model for AI generation"""
    response: str = Field(..., description="AI-generated response")
    model: str = Field(..., description="AI model used")
    provider: str = Field(..., description="AI provider used")

# Initialize AI provider
ai_provider = get_ai_provider()

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "service": "Dental Assistant AI Service",
        "version": "1.0.0",
        "status": "running",
        "provider": ai_provider.name
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "provider": ai_provider.name,
        "model": ai_provider.model
    }

@app.post("/generate", response_model=GenerateResponse)
async def generate_response(request: GenerateRequest):
    """
    Generate AI response for dental assistant query
    
    Args:
        request: GenerateRequest containing user message and optional patient context
        
    Returns:
        GenerateResponse with AI-generated response
    """
    try:
        logger.info(f"Generating response for message: {request.message[:50]}...")
        
        # Build context string
        context_parts = []
        if request.patient_context:
            if request.patient_context.name:
                context_parts.append(f"Patient Name: {request.patient_context.name}")
            if request.patient_context.date_of_birth:
                context_parts.append(f"Date of Birth: {request.patient_context.date_of_birth}")
            if request.patient_context.medical_notes:
                context_parts.append(f"Medical Notes: {request.patient_context.medical_notes}")
        
        context = "\n".join(context_parts) if context_parts else None
        
        # Generate response using AI provider
        response = await ai_provider.generate(request.message, context)
        
        logger.info("Response generated successfully")
        
        return GenerateResponse(
            response=response,
            model=ai_provider.model,
            provider=ai_provider.name
        )
        
    except Exception as e:
        logger.error(f"Error generating response: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate AI response: {str(e)}"
        )

if __name__ == "__main__":
    import uvicorn
    
    port = int(os.getenv("PORT", 8000))
    host = os.getenv("HOST", "0.0.0.0")
    
    logger.info(f"Starting AI service on {host}:{port}")
    logger.info(f"Using AI provider: {ai_provider.name}")
    
    uvicorn.run(app, host=host, port=port)

