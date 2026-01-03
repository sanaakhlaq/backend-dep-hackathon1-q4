import os
import sys
import time
from pathlib import Path
from qdrant_client import QdrantClient
from dotenv import load_dotenv

load_dotenv()

# --- LINE 21 SUPER FIX START ---
# System paths ko set karna taake koi folder miss na ho
current_dir = Path(__file__).resolve().parent
sys.path.append(str(current_dir))
sys.path.append(str(current_dir / "src"))

try:
    # Sabse pehle standard path check karein
    from src.ingestion.embedder import Embedder
except ImportError:
    try:
        # Phir alternate path check karein
        from ingestion.embedder import Embedder
    except ImportError:
        # AGAR FILE NA MILE TOH YE BACKUP CHALEGA (Line 21 Fix)
        import cohere
        class Embedder:
            def __init__(self):
                api_key = os.getenv("COHERE_API_KEY")
                self.client = cohere.Client(api_key)
            def generate_embeddings(self, texts):
                # Naya simple syntax
                res = self.client.embed(texts=texts, model="embed-english-v3.0", input_type="search_query")
                return res.embeddings
# --- FIX END ---

class ChatService:
    def __init__(self):
        # Qdrant configuration
        self.qdrant_url = os.getenv("QDRANT_URL")
        self.qdrant_api_key = os.getenv("QDRANT_API_KEY")

        self.client = QdrantClient(
            url=self.qdrant_url,
            api_key=self.qdrant_api_key,
            check_compatibility=False
        )
        
        # Yahan Error khatam ho jayega
        self.embedder = Embedder()
        self.collection_name = "book_content"
        print("🚀 BACKEND IS LIVE: Ready for Chat!")

    def process_query_with_rag(self, user_query: str, session_id: str):
        try:
            # 1. User query ko embedding mein badalna
            embeddings = self.embedder.generate_embeddings([user_query])
            query_vector = embeddings[0]

            # 2. Qdrant search
            search_result = self.client.search(
                collection_name=self.collection_name,
                query_vector=query_vector,
                limit=3
            )

            if not search_result:
                return {"response": "I couldn't find an answer in the book.", "session_id": session_id}

            # 3. Payload se text nikalna
            context = search_result[0].payload.get("text", "No context found")
            return {"response": context, "session_id": session_id}

        except Exception as e:
            print(f"Chat Error: {e}")
            return {"response": f"Backend Error: {str(e)}", "session_id": session_id}

chat_service = ChatService()