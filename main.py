import os
import sys
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn
from dotenv import load_dotenv

# Path setup: Current folder ko priority dena
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

load_dotenv()

app = FastAPI(title="Humanoid Robotics AI")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Models
class ChatRequest(BaseModel):
    message: str
    session_id: str = "test_user"

class ChatResponseModel(BaseModel):
    response: str
    session_id: str

# Imports - Direct import kyunke file sath hi pari hai
try:
    from chat_service import chat_service
    print("✅ SUCCESS: Chat Service loaded!")
except ImportError as e:
    print(f"❌ IMPORT ERROR: {e}")
    print("Tip: Terminal mein 'pip install cohere qdrant-client' lazmi chalayein.")

@app.get("/")
async def root():
    return {"status": "Online", "message": "Humanoid Robotics Backend is Ready"}

@app.post("/chat", response_model=ChatResponseModel)
async def chat(chat_request: ChatRequest):
    try:
        result = chat_service.process_query_with_rag(
            user_query=chat_request.message,
            session_id=chat_request.session_id
        )
        return ChatResponseModel(
            response=result["response"],
            session_id=chat_request.session_id
        )
    except Exception as e:
        return ChatResponseModel(response=f"Error: {str(e)}", session_id=chat_request.session_id)

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)