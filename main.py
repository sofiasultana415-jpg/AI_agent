from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

class ChatRequest(BaseModel):
    message: str

# 🧠 SIMPLE MEMORY (per server run)
chat_memory = []

@app.post("/chat")
async def chat(req: ChatRequest):
    # store user message
    chat_memory.append({"role": "user", "content": req.message})

    # 🤖 fake AI reply (for now)
    reply = f"You said: {req.message}"

    # store bot reply
    chat_memory.append({"role": "assistant", "content": reply})

    return {
        "reply": reply,
        "memory": chat_memory[-6:]  # last 3 messages
    }
