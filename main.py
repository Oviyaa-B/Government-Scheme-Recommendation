# main.py
import os
import sys
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from engine import run_agentic_recommendation

# Pre-flight check: Verify the Google API Key environment variable is configured
if not os.environ.get("GOOGLE_API_KEY"):
    print("\n[ERROR] GOOGLE_API_KEY environment variable is missing!")
    print("Please set your API key in the terminal before starting the server:")
    print('Run this command: $env:GOOGLE_API_KEY="your_api_key_here"\n')
    sys.exit(1)

app = FastAPI(title="Agentic Scheme Recommender API")

class ChatRequest(BaseModel):
    message: str
    history: str = ""

@app.post("/api/chat")
async def chat_endpoint(payload: ChatRequest):
    try:
        # Pass user query and running history text straight to our AI Agent execution loop
        recommendation = run_agentic_recommendation(payload.message, payload.history)
        return {"response": recommendation}
    except Exception as e:
        # Catch unexpected model runtime exceptions safely
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    # Start the local development server hosting the API endpoints
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)