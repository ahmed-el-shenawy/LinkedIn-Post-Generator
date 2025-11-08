from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from enum import Enum
import logging

from agents import LinkedInPostCrew

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="LinkedIn Post Generator API",
    description="Multi-agent system for generating and posting LinkedIn content",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ToneEnum(str, Enum):
    PROFESSIONAL = "professional"
    CASUAL = "casual"
    INSPIRING = "inspiring"
    EDUCATIONAL = "educational"

class PostRequest(BaseModel):
    description: str = Field(..., min_length=10, max_length=500, description="Brief description of the post")
    tone: ToneEnum = Field(default=ToneEnum.PROFESSIONAL, description="Tone of the post")
    include_hashtags: bool = Field(default=True, description="Include hashtags in the post")
    auto_post: bool = Field(default=False, description="Automatically post to LinkedIn")

class PostResponse(BaseModel):
    success: bool
    post_content: str
    post_id: str | None = None
    message: str

@app.get("/")
async def root():
    return {
        "service": "LinkedIn Post Generator",
        "status": "running",
        "version": "1.0.0"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

@app.post("/generate-post", response_model=PostResponse)
async def generate_post(request: PostRequest):
    """
    Generate LinkedIn post using multi-agent system
    """
    try:
        logger.info(f"Generating post with description: {request.description[:50]}...")
        
        crew = LinkedInPostCrew(
            description=request.description,
            tone=request.tone.value,
            include_hashtags=request.include_hashtags,
            auto_post=request.auto_post
        )
        
        result = crew.run()
        
        logger.info("Post generated successfully")
        return PostResponse(
            success=True,
            post_content=result["post_content"],
            post_id=result.get("post_id"),
            message="Post generated successfully" + (" and posted to LinkedIn" if request.auto_post else "")
        )
        
    except Exception as e:
        logger.error(f"Error generating post: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Error generating post: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)