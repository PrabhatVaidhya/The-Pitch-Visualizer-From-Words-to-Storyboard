from fastapi import FastAPI, Request, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from typing import List, Optional
import os
from dotenv import load_dotenv

load_dotenv(override=True)

from utils.nlp import segment_text
from utils.ai_services import refine_prompt, generate_image

app = FastAPI(title="The Pitch Visualizer")

# Ensure directories exist for static files
os.makedirs("static/css", exist_ok=True)
os.makedirs("static/js", exist_ok=True)
os.makedirs("templates", exist_ok=True)

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

class SegmentRequest(BaseModel):
    narrative: str

class SegmentResponse(BaseModel):
    segments: List[str]

class PanelRequest(BaseModel):
    scene: str
    style: Optional[str] = "default"

class PanelResponse(BaseModel):
    scene: str
    refined_prompt: str
    image_url: str

@app.get("/")
async def root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/api/segment", response_model=SegmentResponse)
async def api_segment(req: SegmentRequest):
    segments = segment_text(req.narrative)
    if not segments:
        raise HTTPException(status_code=400, detail="Could not segment empty or invalid text.")
    return SegmentResponse(segments=segments)

@app.post("/api/generate-panel", response_model=PanelResponse)
async def api_generate_panel(req: PanelRequest):
    api_key = os.getenv("HUGGINGFACE_API_KEY")
    if not api_key:
        raise HTTPException(status_code=500, detail="Server Hugging Face API Key not configured. Please add HUGGINGFACE_API_KEY to your .env file.")
    
    refined_prompt = await refine_prompt(api_key, req.scene, req.style)
    image_url = await generate_image(api_key, refined_prompt)
    
    return PanelResponse(
        scene=req.scene,
        refined_prompt=refined_prompt,
        image_url=image_url
    )
