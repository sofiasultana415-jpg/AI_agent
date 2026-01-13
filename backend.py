from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from openai import OpenAI
from config import OPENAI_API_KEY

# --------------------
# APP SETUP
# --------------------
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --------------------
# OPENAI CLIENT
# --------------------
client = OpenAI(api_key=OPENAI_API_KEY)

# --------------------
# LOAD FAQ
# --------------------
with open("data/faq.txt", "r", encoding="utf-8") as f:
    faq_content = f.read()

# --------------------
# 🧠 SESSION MEMORY
# --------------------
sessions = {}
appointments = {}


# --------------------
# REQUEST MODEL
# --------------------
class ChatRequest(BaseModel):
    message: str
    session_id: str


# --------------------
# CHAT ENDPOINT
# --------------------
@app.post("/chat")
def chat(req: ChatRequest):
    session = req.session_id

    if session not in sessions:
        sessions[session] = [
            {"role": "system", "content": "You are a polite clinic assistant for MedLife Wellness Clinic."}
        ]
        appointments[session] = {}

    message = req.message.lower()

    # 🏥 APPOINTMENT INTENT
    if "appointment" in message or "book" in message:
        appointments[session]["step"] = "doctor"
        return {"reply": "Sure 😊 Which doctor do you want to book?\n1️⃣ Dr. Rao (Cardiologist)\n2️⃣ Dr. Priya (Dermatologist)\n3️⃣ Dr. Kumar (Pediatrician)"}

    # 👨‍⚕️ DOCTOR SELECTION
    if appointments[session].get("step") == "doctor":
        if "rao" in message:
            appointments[session]["doctor"] = "Dr. Rao"
        elif "priya" in message:
            appointments[session]["doctor"] = "Dr. Priya"
        elif "kumar" in message:
            appointments[session]["doctor"] = "Dr. Kumar"
        else:
            return {"reply": "Please choose a valid doctor 😊"}

        appointments[session]["step"] = "time"
        return {"reply": f"Great! What time would you prefer?\n🕘 10:00 AM\n🕛 12:00 PM\n🕓 4:00 PM\n🕕 6:00 PM"}

    # ⏰ TIME SELECTION
    if appointments[session].get("step") == "time":
        appointments[session]["time"] = req.message
        doctor = appointments[session]["doctor"]
        time = appointments[session]["time"]

        appointments[session]["step"] = "done"
        return {"reply": f"✅ Your appointment with {doctor} at {time} is confirmed. We’ll contact you shortly!"}

    # 🤖 NORMAL AI CHAT
    sessions[session].append({"role": "user", "content": req.message})

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=sessions[session],
        temperature=0
    )

    reply = response.choices[0].message.content.strip()
    sessions[session].append({"role": "assistant", "content": reply})

    return {"reply": reply}

# --------------------
# HEALTH CHECK
# --------------------
@app.get("/")
def root():
    return {"message": "AI Agent backend is running 🚀"}
