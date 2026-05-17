import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import uvicorn
from dotenv import load_dotenv

# Load environment variables at the very beginning
load_dotenv()

# Verify GROQ key exists (without printing the whole key)
if not os.getenv("GROQ_API_KEY"):
    print("WARNING: GROQ_API_KEY not found in environment!")
else:
    print("SUCCESS: GROQ_API_KEY loaded.")

# Import direct tool functions
from mcp_server import scrape_github, analyze_profile, generate_card_html, save_card

app = FastAPI(title="GitHub Dev Card Generator API (Groq Edition)")

# 1. Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ensure static directory exists
STATIC_DIR = "static"
CARDS_DIR = os.path.join(STATIC_DIR, "cards")
os.makedirs(CARDS_DIR, exist_ok=True)

# 2. Mount static files to serve cards
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

class GenerateRequest(BaseModel):
    username: str

@app.get("/health")
async def health():
    """Health check for Cloud Run."""
    return {"status": "healthy"}

@app.post("/generate")
async def generate(request: GenerateRequest):
    """
    Orchestrates the card generation tools directly using Groq.
    """
    username = request.username.strip()
    if not username:
        raise HTTPException(status_code=400, detail="Username is required")

    try:
        # Step 1: Scrape
        github_data = await scrape_github(username)
        if "error" in github_data:
            raise HTTPException(status_code=404, detail=github_data["error"])

        # Step 2: Analyze (Uses Groq)
        analysis = await analyze_profile(github_data)

        # Step 3: Generate HTML
        html = await generate_card_html(username, github_data, analysis)

        # Step 4: Save
        card_path = await save_card(username, html)

        return {
            "status": "success",
            "username": username,
            "card_url": card_path,
            "theme": analysis.get("card_theme")
        }
    except HTTPException as he:
        raise he
    except Exception as e:
        print(f"Generation Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/card/{username}")
async def get_card(username: str):
    """Direct endpoint to serve a specific user's card."""
    card_path = os.path.join(CARDS_DIR, f"{username}.html")
    if not os.path.exists(card_path):
        raise HTTPException(status_code=404, detail="Card not found for this user")
    
    with open(card_path, "r", encoding="utf-8") as f:
        return f.read()

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8080)
