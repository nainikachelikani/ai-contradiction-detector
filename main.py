import os
import json
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from sentence_transformers import CrossEncoder
import ollama

app = FastAPI(title="AI Contradiction Detector")

# Enable CORS for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace "*" with "http://localhost:5173"
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load the Cross-Encoder filter on startup
encoder = CrossEncoder('cross-encoder/nli-deberta-v3-xsmall')

class ClaimRequest(BaseModel):
    claim_a: str
    claim_b: str

@app.post("/analyze/stream")
async def analyze_claims_stream(request: ClaimRequest):
    # 1. The Filter: Run the fast Cross-Encoder model
    scores = encoder.predict([(request.claim_a, request.claim_b)])
    prediction_index = scores.argmax(axis=1)[0]
    
    # 2. Define an Async Generator to stream data chunks
    async def event_generator():
        # If no contradiction (index 0 = Contradiction), yield a single message
        if prediction_index != 0:
            yield f"data: {json.dumps({'status': 'No Contradiction', 'token': 'Claims agree or are unrelated.'})}\n\n"
            return

        # 3. Format the prompt if a contradiction is found
        prompt = f"""
        You are a scientific analyzer. Explain the exact methodological or result difference between these two claims. Keep it under 50 words.
        
        Claim A: {request.claim_a}
        Claim B: {request.claim_b}
        """
        
        # Read the Ollama host dynamically from Docker environment variable or default to localhost
        ollama_host = os.getenv("OLLAMA_HOST", "http://localhost:11434")
        client = ollama.AsyncClient(host=ollama_host)
        
        try:
            # Request streaming response from Ollama
            stream = await client.chat(
                model='llama3.2',
                messages=[{'role': 'user', 'content': prompt}],
                stream=True
            )
            
            # Loop through the async iterator and yield tokens as SSE packets
            async for chunk in stream:
                token = chunk['message']['content']
                if token:
                    yield f"data: {json.dumps({'status': 'streaming', 'token': token})}\n\n"
                    
        except Exception as e:
            yield f"data: {json.dumps({'error': str(e)})}\n\n"
            
    # 4. Return the StreamingResponse with the correct media type for SSE
    return StreamingResponse(event_generator(), media_type="text/event-stream")