"""
Nexovate Creative Intelligence System - FastAPI Backend

Main entry point for the API server.
Provides endpoints for content generation and system management.
"""
import os
from pathlib import Path
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional

# Set working directory to app folder for relative paths
os.chdir(Path(__file__).parent)

from .config import settings
from .modules import (
    get_brand_brain,
    get_pattern_engine,
    get_intent_layer,
    get_content_generator,
    get_asset_guidance,
    ContentPattern,
)


# ============================================================
# Startup/Shutdown Events
# ============================================================

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize modules on startup"""
    print("🚀 Starting Nexovate Creative AI...")
    
    # Initialize all modules
    print("  ✓ Loading Brand Brain...")
    get_brand_brain("./data/brand_rules.json")
    
    print("  ✓ Loading Pattern Engine...")
    get_pattern_engine("./data/faiss_index")
    
    print("  ✓ Loading Intent Layer...")
    get_intent_layer()
    
    print("  ✓ Loading Content Generator...")
    get_content_generator()
    
    print("  ✓ Loading Asset Guidance...")
    get_asset_guidance()
    
    print("✅ System ready!")
    
    yield
    
    # Cleanup
    print("👋 Shutting down...")


# ============================================================
# FastAPI App
# ============================================================

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="AI-powered creative content generation for social media",
    lifespan=lifespan,
)

# CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================
# Request/Response Models
# ============================================================

class GenerateRequest(BaseModel):
    """Request model for content generation"""
    prompt: str
    include_asset_guidance: bool = True


class GenerateResponse(BaseModel):
    """Response model for generated content"""
    success: bool
    intent: dict
    content: dict
    asset_guidance: Optional[dict] = None
    processing_info: dict


class PatternRequest(BaseModel):
    """Request model for adding new patterns"""
    pattern_id: str
    category: str
    name: str
    description: str
    effectiveness_score: float = 0.8
    best_for: list[str]
    structure: str
    example: Optional[str] = None
    psychological_trigger: Optional[str] = None


# ============================================================
# API Endpoints
# ============================================================

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
        "message": "Welcome to Nexovate Creative AI! Use POST /generate to create content."
    }


@app.post("/generate", response_model=GenerateResponse)
async def generate_content(request: GenerateRequest):
    """
    Generate creative content from a natural language prompt.
    
    Example prompts:
    - "Create an Instagram reel for AI chatbot for real estate"
    - "Make a Twitter post about AI automation"
    - "Design a carousel about the benefits of AI analytics"
    """
    try:
        # Step 1: Extract intent
        intent_layer = get_intent_layer()
        intent = intent_layer.extract(request.prompt)
        
        # Step 2: Generate content
        generator = get_content_generator()
        content = generator.generate(intent)
        
        # Step 3: Generate asset guidance if requested
        asset_guidance_data = None
        if request.include_asset_guidance:
            asset_engine = get_asset_guidance()
            is_video = intent.format_type.value in ['reel', 'video', 'story']
            guidance = asset_engine.generate_guidance(content.visual_layout, for_video=is_video)
            
            # Convert to dict for JSON response
            asset_guidance_data = {
                'image_prompts': [p.model_dump() for p in guidance.image_prompts],
                'figma_spec': guidance.figma_spec.model_dump() if guidance.figma_spec else None,
                'video_guidelines': guidance.video_guidelines.model_dump() if guidance.video_guidelines else None,
            }
        
        return GenerateResponse(
            success=True,
            intent=intent.model_dump(),
            content=content.model_dump(),
            asset_guidance=asset_guidance_data,
            processing_info={
                'modules_activated': [
                    'Intent Layer',
                    'Brand Brain',
                    'Pattern Engine',
                    'Content Generator',
                    'Asset Guidance' if request.include_asset_guidance else None
                ],
                'patterns_matched': len(content.patterns_used),
                'brand_compliance_score': content.brand_compliance.get('score', 0),
            }
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/patterns")
async def list_patterns():
    """List all available content patterns"""
    engine = get_pattern_engine()
    patterns = [p.model_dump() for p in engine.patterns]
    categories = engine.get_all_categories()
    
    return {
        'total_patterns': len(patterns),
        'categories': categories,
        'patterns': patterns
    }


@app.post("/patterns")
async def add_pattern(request: PatternRequest):
    """Add a new content pattern to the engine"""
    try:
        engine = get_pattern_engine()
        
        pattern = ContentPattern(
            pattern_id=request.pattern_id,
            category=request.category,
            name=request.name,
            description=request.description,
            effectiveness_score=request.effectiveness_score,
            best_for=request.best_for,
            structure=request.structure,
            example=request.example,
            psychological_trigger=request.psychological_trigger
        )
        
        engine.add_pattern(pattern)
        engine.save()
        
        return {
            'success': True,
            'message': f"Pattern '{request.name}' added successfully",
            'total_patterns': len(engine.patterns)
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/patterns/search")
async def search_patterns(query: str, limit: int = 5):
    """Search for relevant patterns using semantic similarity"""
    engine = get_pattern_engine()
    results = engine.find_patterns(query, k=limit)
    
    return {
        'query': query,
        'results': [p.model_dump() for p in results]
    }


@app.get("/brand/rules")
async def get_brand_rules():
    """Get current brand rules and guidelines"""
    brain = get_brand_brain()
    
    return {
        'identity': brain.get_brand_info(),
        'tone': brain.get_tone_guidance(),
        'visuals': brain.get_visual_guidelines()
    }


@app.get("/brand/industries")
async def get_industries():
    """Get supported industries with messaging context"""
    brain = get_brand_brain()
    industries = brain.rules.get('target_industries', [])
    
    return {'industries': industries}


@app.get("/brand/services")
async def get_services():
    """Get supported services with context"""
    brain = get_brand_brain()
    services = brain.rules.get('services', [])
    
    return {'services': services}


@app.post("/brand/validate")
async def validate_content(content: dict):
    """Validate content against brand rules"""
    brain = get_brand_brain()
    result = brain.validate(content)
    
    return result.model_dump()


@app.get("/tools/setup/{tool_name}")
async def get_tool_setup(tool_name: str):
    """Get setup guide for a specific creative tool"""
    asset_engine = get_asset_guidance()
    guide = asset_engine.get_tool_setup_guide(tool_name)
    
    return {
        'tool': tool_name,
        'guide': guide
    }


# ============================================================
# Run with uvicorn
# ============================================================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
